"""A short-lived, loopback-only forward for an explicitly selected development URL."""
import os, shutil, tempfile, desktop, socket, subprocess, time, sys
from urllib.parse import urlsplit
from hosts import machine

def endpoint(url):
    u=urlsplit(url)
    if u.scheme not in ('http','https') or u.hostname not in ('127.0.0.1','localhost','::1') or u.username is not None or not u.port:
        raise ValueError('Wymagany adres localhost z portem')
    return u

def launch(host,url):
    u=endpoint(url)
    if machine(host).get('host')!=host: raise ValueError('Herdr machine name must match the SSH alias')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    dest='[::1]' if u.hostname=='::1' else '127.0.0.1'
    cmd=[shutil.which('ssh') or 'ssh','-NT','-S','none','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
         '-o','ExitOnForwardFailure=yes','-o','ConnectTimeout=6','-o','ForwardAgent=no',
         '-L',f'127.0.0.1:{port}:{dest}:{u.port}',host]
    proc=subprocess.Popen(cmd,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(80):
            if proc.poll() is not None: break
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=.15): pass
            except OSError:
                time.sleep(.1)
                continue
            target=u._replace(netloc=f'{u.hostname if u.hostname=="localhost" else "127.0.0.1"}:{port}').geturl()
            desktop.browser(target)
            with open(sys.argv[3],'w') as stream: stream.write('ok')
            proc.wait(timeout=900)
            return
        raise ValueError('Could not open SSH tunnel')
    except subprocess.TimeoutExpired: pass
    finally:
        if proc.poll() is None: proc.terminate()

def start(host,url):
    endpoint(url)
    with tempfile.TemporaryDirectory() as folder:
        marker=os.path.join(folder,'ready')
        worker=subprocess.Popen([sys.executable,'-B',__file__,host,url,marker],
            start_new_session=os.name!='nt',stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(160):
            if os.path.isfile(marker): return
            if worker.poll() is not None: break
            time.sleep(.1)
        raise ValueError('SSH unavailable / check alias and connection')

if __name__=='__main__': launch(*sys.argv[1:3])
