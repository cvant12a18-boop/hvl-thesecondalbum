import argparse
import ssl
import shutil
import socket
import subprocess
import webbrowser
from http.server import SimpleHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_CERTFILE = BASE_DIR / 'cert.pem'
DEFAULT_KEYFILE = BASE_DIR / 'key.pem'

class StaticServerHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, directory=None, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)


def find_free_port(start_port=8000, max_port=8100):
    for port in range(start_port, max_port + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            if sock.connect_ex(('127.0.0.1', port)) != 0:
                return port
    raise RuntimeError('No free port found in range 8000-8100')


def generate_self_signed_cert(certfile, keyfile, hostname='localhost'):
    try:
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.x509.oid import NameOID
    except ImportError as exc:
        raise RuntimeError(
            'cryptography is required to generate a self-signed certificate. '
            'Install it with `python -m pip install cryptography`.'
        ) from exc
    from datetime import datetime, timedelta
    import ipaddress

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COMMON_NAME, hostname),
    ])
    alt_names = [x509.DNSName(hostname), x509.DNSName('localhost')]
    try:
        alt_names.append(x509.IPAddress(ipaddress.IPv4Address('127.0.0.1')))
    except Exception:
        pass

    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.utcnow())
        .not_valid_after(datetime.utcnow() + timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName(alt_names), critical=False)
        .sign(key, hashes.SHA256())
    )

    certfile.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    keyfile.write_bytes(key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ))


def ensure_cert_files(certfile, keyfile):
    certfile = Path(certfile) if certfile else DEFAULT_CERTFILE
    keyfile = Path(keyfile) if keyfile else DEFAULT_KEYFILE

    if certfile.exists() and keyfile.exists():
        return str(certfile), str(keyfile)
    if certfile.exists() != keyfile.exists():
        raise RuntimeError('Both certificate and key files must exist for HTTPS.')

    try:
        generate_self_signed_cert(certfile, keyfile)
        print(f'Generated self-signed certificate: {certfile} and {keyfile}')
    except RuntimeError:
        openssl = shutil.which('openssl')
        if not openssl:
            raise
        subprocess.run([
            openssl,
            'req',
            '-x509',
            '-newkey',
            'rsa:2048',
            '-nodes',
            '-keyout', str(keyfile),
            '-out', str(certfile),
            '-days', '365',
            '-subj', '/CN=localhost',
        ], check=True)
        print(f'Generated self-signed certificate with openssl: {certfile} and {keyfile}')

    return str(certfile), str(keyfile)


def get_local_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(('8.8.8.8', 80))
            return sock.getsockname()[0]
    except Exception:
        return None


def run_server(port, https=False, certfile=None, keyfile=None, open_browser=True):
    server_address = ('0.0.0.0', port)
    with HTTPServer(server_address, StaticServerHandler) as httpd:
        if https:
            certfile, keyfile = ensure_cert_files(certfile, keyfile)
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(certfile=certfile, keyfile=keyfile)
            httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
            url = f'https://localhost:{port}/'
        else:
            url = f'http://127.0.0.1:{port}/'

        print(f'Serving HVL Web Player at {url}')
        if not https:
            local_ip = get_local_ip()
            if local_ip:
                print(f'Open on your phone (same Wi-Fi): http://{local_ip}:{port}/')
            else:
                print('Open on your phone from the same network using your computer IP and port.')
        else:
            print('Note: HTTPS is self-signed. If the browser blocks playback, rerun without --https or accept the certificate warning.')
            print('For phone access, HTTP is usually easier unless the phone accepts the cert.')
        if open_browser:
            try:
                webbrowser.open(url)
            except Exception:
                pass

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\nServer stopped by user.')


def main():
    parser = argparse.ArgumentParser(description='Run the HVL Web Player locally.')
    parser.add_argument('-p', '--port', type=int, default=8000, help='Port to serve on (default: 8000)')
    parser.add_argument('--https', action='store_true', help='Serve using HTTPS. Uses cert.pem/key.pem if none specified. Only use when you accept the browser warning.')
    parser.add_argument('--certfile', type=str, default=None, help='Path to TLS certificate file (PEM format).')
    parser.add_argument('--keyfile', type=str, default=None, help='Path to TLS private key file (PEM format).')
    parser.add_argument('--no-browser', action='store_true', help='Do not automatically open the default web browser.')
    args = parser.parse_args()

    if args.https and (args.certfile and not args.keyfile or args.keyfile and not args.certfile):
        parser.error('--https requires both --certfile and --keyfile when one is specified.')

    port = args.port
    try:
        run_server(port, https=args.https, certfile=args.certfile, keyfile=args.keyfile, open_browser=not args.no_browser)
    except OSError:
        fallback = find_free_port(port + 1)
        print(f'Port {port} is busy, switching to {fallback}.')
        run_server(fallback, https=args.https, certfile=args.certfile, keyfile=args.keyfile, open_browser=not args.no_browser)


if __name__ == '__main__':
    main()
