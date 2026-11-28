# -*- coding: utf-8 -*-
"""Diagnóstico da máquina para dublagem por IA. Só LÊ: não instala nem altera nada.

  python tools/diagnostico.py                 resumo e recomendação
  python tools/diagnostico.py --json          o mesmo em JSON (para o config.json)
  python tools/diagnostico.py --pasta D:/jogos  mede o espaço livre nesse disco

Usa só a biblioteca padrão do Python (3.8+). Funciona no Windows, Linux e macOS.
"""
import argparse, json, os, platform, re, shutil, subprocess, sys

GB = 1024 ** 3


FALHAS = []   # comandos que existem mas falharam (diferente de "não instalado"); vão para os avisos


def roda(cmd, timeout=20):
    """Saída do comando, ou '' se ele não existe ou falhou. Falha de comando existente fica registrada em FALHAS."""
    if not shutil.which(cmd[0]) and not os.path.isfile(cmd[0]):
        return ''
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            FALHAS.append(f"{os.path.basename(cmd[0])} saiu com código {r.returncode}: {(r.stderr or '').strip()[:120]}")
            return ''
        return r.stdout
    except Exception as e:  # noqa: BLE001
        FALHAS.append(f"{os.path.basename(cmd[0])}: {e}"[:160])
        return ''


def ram_gb():
    """(total, disponível) em GB; None onde não deu para medir."""
    s = platform.system()
    try:
        if s == 'Windows':
            import ctypes

            class M(ctypes.Structure):
                _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('total', ctypes.c_ulonglong),
                            ('avail', ctypes.c_ulonglong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong),
                            ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('ae', ctypes.c_ulonglong)]
            m = M(); m.l = ctypes.sizeof(M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
            return m.total / GB, m.avail / GB
        if s == 'Linux':
            info = {}
            for l in open('/proc/meminfo'):
                k, v = l.split(':', 1)
                info[k] = int(v.split()[0]) * 1024 / GB
            return info.get('MemTotal'), info.get('MemAvailable')
        if s == 'Darwin':
            return int(roda(['sysctl', '-n', 'hw.memsize']).strip()) / GB, None
    except Exception:
        pass
    return None, None


def disco_livre_gb(pasta):
    """Espaço livre no disco da pasta; se ela ainda não existe, mede no primeiro diretório pai que existe."""
    p = os.path.abspath(pasta)
    while p and not os.path.exists(p):
        pai = os.path.dirname(p)
        if pai == p:
            break
        p = pai
    try:
        return round(shutil.disk_usage(p).free / GB, 1), p
    except OSError:
        return None, p


def gpus():
    """lista de {nome, vram_gb, fabricante}"""
    out = []
    # NVIDIA (qualquer sistema)
    for l in roda(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader,nounits']).splitlines():
        if ',' in l:
            n, mem = l.rsplit(',', 1)
            out.append(dict(nome=n.strip(), vram_gb=round(float(mem) / 1024, 1), fabricante='NVIDIA'))
    s = platform.system()
    if s == 'Windows':
        try:
            import winreg
            base = r'SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, base)
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(k, i); i += 1
                except OSError:
                    break
                if not re.fullmatch(r'\d{4}', sub):
                    continue
                try:
                    kk = winreg.OpenKey(k, sub)
                    nome = winreg.QueryValueEx(kk, 'DriverDesc')[0]
                    try:
                        mem = winreg.QueryValueEx(kk, 'HardwareInformation.qwMemorySize')[0]
                    except OSError:
                        mem = winreg.QueryValueEx(kk, 'HardwareInformation.MemorySize')[0]
                        mem = int.from_bytes(mem, 'little') if isinstance(mem, bytes) else mem
                except OSError:
                    continue
                if any(nome == g['nome'] for g in out) or 'Basic' in nome or 'Virtual' in nome:
                    continue
                fab = 'AMD' if re.search(r'AMD|Radeon', nome, re.I) else 'Intel' if 'Intel' in nome else \
                    'NVIDIA' if re.search(r'NVIDIA|GeForce|RTX', nome, re.I) else '?'
                if fab == 'NVIDIA' and any(g['fabricante'] == 'NVIDIA' for g in out):
                    continue
                out.append(dict(nome=nome, vram_gb=round(int(mem) / GB, 1), fabricante=fab))
        except Exception:
            pass
    elif s == 'Linux':
        for d in sorted(os.listdir('/sys/class/drm')) if os.path.isdir('/sys/class/drm') else []:
            p = f'/sys/class/drm/{d}/device/mem_info_vram_total'
            if re.fullmatch(r'card\d+', d) and os.path.exists(p):
                nome = roda(['cat', f'/sys/class/drm/{d}/device/product_name']).strip() or f'AMD ({d})'
                out.append(dict(nome=nome, vram_gb=round(int(open(p).read()) / GB, 1), fabricante='AMD'))
    elif s == 'Darwin':
        t = roda(['system_profiler', 'SPDisplaysDataType'])
        for n in re.findall(r'Chipset Model: (.+)', t):
            out.append(dict(nome=n.strip(), vram_gb=None, fabricante='Apple' if 'Apple' in n else '?'))
    return out


def torch_info():
    code = ('import json,torch;d=torch.cuda.is_available();'
            'm=bool(getattr(getattr(torch.backends,"mps",None),"is_available",lambda:False)());'
            'print(json.dumps(dict(versao=torch.__version__,gpu=d or m,mps=m,'
            'rocm=bool(getattr(torch.version,"hip",None)),'
            'nome=torch.cuda.get_device_name(0) if d else ("Apple MPS" if m else None))))')
    s = roda([sys.executable, '-c', code], timeout=60).strip().splitlines()
    try:
        return json.loads(s[-1])
    except Exception:
        return None


def placa_principal(lista):
    """A placa que vai trabalhar: entre as compatíveis (NVIDIA/AMD, ou Apple), a de mais VRAM.
    Só cai para 'qualquer uma' se não houver compatível (ex.: notebook com Intel + NVIDIA não vista pelo driver)."""
    compat = [g for g in lista if g['fabricante'] in ('NVIDIA', 'AMD', 'Apple')]
    base = compat or lista
    return max(base, key=lambda x: x['vram_gb'] or 0) if base else None


def recomenda(d, pod_usd_h):
    g = placa_principal(d['gpus'])
    vram = (g or {}).get('vram_gb') or 0
    fab = (g or {}).get('fabricante')
    ram = d['ram_gb'] or 0
    livre = d['disco_livre_gb'] or 0
    r, avisos = [], []
    if fab in ('NVIDIA', 'AMD') and vram >= 8:
        r.append('A (OmniVoice local, custo zero): VIÁVEL'
                 + (' — ritmo bom' if vram >= 12 and fab == 'NVIDIA' else ' — mais lento; ver cortes do doc 01 §3'))
    elif fab == 'Apple':
        r.append('A (OmniVoice local): possível no Apple Silicon, não testado; comece por um piloto pequeno')
    else:
        r.append('A (OmniVoice local): só como piloto de poucas falas (sem GPU adequada ≥ 8 GB)')
    if vram >= 15 and ram >= 30:   # placa "de 16 GB" aparece com ~15,9; "32 GB" de RAM com ~31,9
        r.append('B (Drama 3 local): VIÁVEL, mas lento (~30 falas/h no método completo); bom para piloto e conserto')
    else:
        r.append('B (Drama 3 local): NÃO recomendado aqui (precisa de ≥ 16 GB de VRAM e ≥ 32 GB de RAM)')
    # ~8 mil falas: ~1h30 de geração + ~45 min de subida e teste; o resto da faixa é folga para imprevistos
    r.append(f'C (Drama 3 no pod): sempre possível; ~8 mil falas ≈ 2–4 h de pod × US$ {pod_usd_h:.2f}/h '
             f'≈ US$ {2 * pod_usd_h:.0f}–{4 * pod_usd_h:.0f} (preço informado por --pod-usd-hora; ver doc 05)')
    if g and fab not in ('NVIDIA', 'AMD', 'Apple'):
        avisos.append(f"Placa '{g['nome']}' sem backend conhecido para estes modelos (CUDA/ROCm/MPS): "
                      'a VRAM sozinha não garante que funcione')
    if fab == 'AMD' and platform.system() == 'Windows':
        avisos.append('AMD no Windows: confira se a sua placa está na lista de suporte do ROCm/HIP antes de contar com ela')
    if d.get('ram_disponivel_gb') is not None and d['ram_disponivel_gb'] < 8:
        avisos.append(f"Só {d['ram_disponivel_gb']:.0f} GB de RAM disponíveis agora: feche programas antes de gerar")
    for f in FALHAS:
        avisos.append('Comando falhou (não é o mesmo que ausente): ' + f)
    if fab == 'AMD':
        avisos.append('AMD: use PyTorch ROCm, exporte MIOPEN_FIND_MODE=2 e gere em bf16 (doc 03 §1)')
    if fab == 'Intel' or not g:
        avisos.append('Sem GPU NVIDIA/AMD adequada: prefira o pod (C) para gerar, e use a máquina para preparar')
    if ram and ram < 16:
        avisos.append(f'RAM de {ram:.0f} GB: pouco para Whisper + modelo de voz juntos; feche outros programas')
    if livre and livre < 80:
        avisos.append(f'Só {livre:.0f} GB livres: modelos + áudio de um jogo pedem 60–150 GB')
    if not d['ffmpeg']:
        avisos.append('ffmpeg não encontrado: necessário (instale e ponha no PATH)')
    t = d['torch']
    if t is None:
        avisos.append('PyTorch não instalado neste Python (normal antes da configuração; use um venv)')
    elif not t['gpu'] and fab in ('NVIDIA', 'AMD', 'Apple'):
        avisos.append('PyTorch instalado SEM acesso à GPU: instale a versão CUDA (NVIDIA), ROCm (AMD) ou com MPS (Mac)')
    return r, avisos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--pasta', default='.')
    ap.add_argument('--pod-usd-hora', type=float, default=1.40,
                    help='preço por hora do pod que você pretende alugar (padrão: referência de nov/2026)')
    a = ap.parse_args()
    rel = platform.release()
    if platform.system() == 'Windows':
        try:
            build = int(platform.version().split('.')[-1])
            rel = f"{'11' if build >= 22000 else rel} (build {build})"
        except ValueError:
            pass
    total, disp = ram_gb()
    livre, onde = disco_livre_gb(a.pasta)
    d = dict(sistema=f'{platform.system()} {rel}', arquitetura=platform.machine(),
             cpu=platform.processor() or platform.machine(), nucleos=os.cpu_count(),
             ram_gb=round(total, 1) if total else None, ram_disponivel_gb=round(disp, 1) if disp else None,
             gpus=gpus(), disco_livre_gb=livre, disco_medido_em=onde,
             python=platform.python_version(), ffmpeg=bool(shutil.which('ffmpeg')), git=bool(shutil.which('git')))
    d['torch'] = torch_info()
    d['placa_principal'] = (placa_principal(d['gpus']) or {}).get('nome')
    d['recomendacao'], d['avisos'] = recomenda(d, a.pod_usd_hora)
    if a.json:
        print(json.dumps(d, ensure_ascii=False, indent=1)); return
    print('=== Máquina ===')
    ram_txt = f"{d['ram_gb']} GB" + (f" ({d['ram_disponivel_gb']} GB disponíveis)" if d['ram_disponivel_gb'] else '')
    print(f"Sistema: {d['sistema']} ({d['arquitetura']}) | CPU: {d['nucleos']} núcleos | RAM: {ram_txt}")
    for g in d['gpus'] or [dict(nome='nenhuma placa detectada', vram_gb=None, fabricante='')]:
        marca = '  <- principal' if g['nome'] == d['placa_principal'] and len(d['gpus']) > 1 else ''
        print(f"GPU: {g['nome']} | VRAM: {g['vram_gb'] if g['vram_gb'] is not None else '?'} GB{marca}")
    print(f"Disco livre em {d['disco_medido_em']}: {d['disco_livre_gb']} GB | Python {d['python']} | "
          f"ffmpeg: {'sim' if d['ffmpeg'] else 'NÃO'} | git: {'sim' if d['git'] else 'não'}")
    t = d['torch']
    print('PyTorch: ' + ('não instalado' if t is None else
                         f"{t['versao']} | GPU: {'sim (' + str(t['nome']) + ')' if t['gpu'] else 'NÃO'}"
                         + (' | ROCm' if t and t.get('rocm') else '')))
    print('\n=== Caminhos (README) ===')
    for x in d['recomendacao']:
        print(' - ' + x)
    if d['avisos']:
        print('\n=== Atenção ===')
        for x in d['avisos']:
            print(' ! ' + x)
    print('\nNada foi instalado nem alterado.')


if __name__ == '__main__':
    main()
