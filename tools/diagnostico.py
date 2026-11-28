# -*- coding: utf-8 -*-
"""Diagnóstico da máquina para dublagem por IA. Só LÊ: não instala nem altera nada.

  python tools/diagnostico.py                 resumo e recomendação
  python tools/diagnostico.py --json          o mesmo em JSON (para o config.json)
  python tools/diagnostico.py --pasta D:/jogos  mede o espaço livre nesse disco

Usa só a biblioteca padrão do Python (3.8+). Funciona no Windows, Linux e macOS.
"""
import argparse, json, os, platform, re, shutil, subprocess, sys

GB = 1024 ** 3


def roda(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.stdout if r.returncode == 0 else ''
    except Exception:
        return ''


def ram_gb():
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
            return m.total / GB
        if s == 'Linux':
            for l in open('/proc/meminfo'):
                if l.startswith('MemTotal'):
                    return int(l.split()[1]) * 1024 / GB
        if s == 'Darwin':
            return int(roda(['sysctl', '-n', 'hw.memsize']).strip()) / GB
    except Exception:
        pass
    return None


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
            base = r'SYSTEM\ControlSet001\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}'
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
            'print(json.dumps(dict(versao=torch.__version__,gpu=d,'
            'rocm=bool(getattr(torch.version,"hip",None)),nome=torch.cuda.get_device_name(0) if d else None)))')
    s = roda([sys.executable, '-c', code], timeout=60).strip().splitlines()
    try:
        return json.loads(s[-1])
    except Exception:
        return None


def recomenda(d):
    g = max(d['gpus'], key=lambda x: x['vram_gb'] or 0) if d['gpus'] else None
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
    r.append('C (Drama 3 no pod): sempre possível; custo estimado de US$ 5–10 para ~8 mil falas (ver doc 05)')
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
    elif not t['gpu'] and fab in ('NVIDIA', 'AMD'):
        avisos.append('PyTorch instalado SEM acesso à GPU: instale a versão CUDA (NVIDIA) ou ROCm (AMD)')
    return r, avisos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--pasta', default='.')
    a = ap.parse_args()
    rel = platform.release()
    if platform.system() == 'Windows':
        try:
            build = int(platform.version().split('.')[-1])
            rel = f"{'11' if build >= 22000 else rel} (build {build})"
        except ValueError:
            pass
    d = dict(sistema=f'{platform.system()} {rel}', arquitetura=platform.machine(),
             cpu=platform.processor() or platform.machine(), nucleos=os.cpu_count(),
             ram_gb=round(ram_gb() or 0, 1), gpus=gpus(),
             disco_livre_gb=round(shutil.disk_usage(os.path.abspath(a.pasta)).free / GB, 1),
             python=platform.python_version(), ffmpeg=bool(shutil.which('ffmpeg')), git=bool(shutil.which('git')))
    d['torch'] = torch_info()
    d['recomendacao'], d['avisos'] = recomenda(d)
    if a.json:
        print(json.dumps(d, ensure_ascii=False, indent=1)); return
    print('=== Máquina ===')
    print(f"Sistema: {d['sistema']} ({d['arquitetura']}) | CPU: {d['nucleos']} núcleos | RAM: {d['ram_gb']} GB")
    for g in d['gpus'] or [dict(nome='nenhuma placa detectada', vram_gb=None, fabricante='')]:
        print(f"GPU: {g['nome']} | VRAM: {g['vram_gb'] if g['vram_gb'] is not None else '?'} GB")
    print(f"Disco livre em {os.path.abspath(a.pasta)}: {d['disco_livre_gb']} GB | Python {d['python']} | "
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
