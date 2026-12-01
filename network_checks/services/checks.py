from dataclasses import dataclass
from typing import Optional
import platform
import subprocess
import re
from statistics import median
import socket
import time
from django.utils import timezone
from hosts.models import Host
from network_checks.models import Chequeo, Alerta

@dataclass
class CheckResult:
    estado: str
    tiempo_respuesta_ms: Optional[int]
    mensaje_error: Optional[str] = None
    
def check_host(host):
    if host.tipo_servicio in ('web', 'api'):
        result = _check_http(host)
    else:
        result = _check_socket(host)
    
    if result.estado == 'up':
        ping_result = ping(host.ip_address)
        if ping_result['estado'] == 'up' and ping_result['tiempo'] is not None:
            result.tiempo_respuesta_ms = ping_result['tiempo']
    else:
        return result

def ejecutar_revision_hosts():
    hosts_revisados = 0
    
    for host in Host.objects.filter(activo=True):
        resultado = check_host(host)
        
        chequeo = Chequeo.objects.create(
            host=host,
            fecha_hora=timezone.now(),
            estado=resultado.estado,
            tiempo_respuesta_ms=resultado.tiempo_respuesta_ms,
        )
        
        if resultado.estado != 'up':
            Alerta.objects.create(
                chequeo=chequeo,
                nivel='critical',
                mensaje=resultado.mensaje_error or 'Host no disponible',
            )
        
        hosts_revisados += 1
    
    return hosts_revisados

def ping(host):
    sys = platform.system().lower()
    if sys == 'windows':
        cmd = ['ping', '-n', '4', '-w', '2000', host]
    else:
        cmd = ['ping', '-c', '4', '-W', '2', host]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
    except (FileNotFoundError, PermissionError, subprocess.TimeoutExpired):
        return {'estado': 'timeout', 'tiempo': None}
    
    output = result.stdout
    times = re.findall(r'(?:time|tiempo)[=<]\s*([\d.]+)\s*m', output, re.IGNORECASE)
    times = [float(t) for t in times]
    
    if times:
        return {
            'estado' : 'up',
            'tiempo' : median(times)
        }
    else:
        return {
            'estado' : 'timeout',
            'tiempo' : None
        }


def _check_http(host):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    
    try:
        inicio = time.time()
        sock.connect((host.ip_address, host.puerto))
        
        request = (
            f'GET / HTTP/1.1\r\n'
            f'Host: {host.ip_address}\r\n'
            f'Connection: close\r\n'
            f'\r\n'
        )
        
        sock.sendall(request.encode())
        response = sock.recv(4096).decode(errors='ignore')
        tiempo_ms = round((time.time() - inicio) * 1000)
        
        if response.startswith('HTTP/'):
            return CheckResult(estado='up', tiempo_respuesta_ms=tiempo_ms)
        else:
            return CheckResult(
                estado='down',
                tiempo_respuesta_ms=None,
                mensaje_error=f'El servicio en {host.ip_address}:{host.puerto} no respondió mediante HTTP'
            )
            
    except socket.timeout:
        return CheckResult(
            estado='timeout',
            tiempo_respuesta_ms=None,
            mensaje_error=f'Timeout al conectar con {host.ip_address}:{host.puerto}'
        )
    
    except OSError as e:
        return CheckResult(
            estado='down',
            tiempo_respuesta_ms=None,
            mensaje_error=f'Error al comprobar HTTP en {host.ip_address}:{host.puerto}: {e}'
        )
    
    finally:
        sock.close()

def _check_socket(host):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)
    
    try:
        inicio = time.time()
        result = sock.connect_ex((host.ip_address, host.puerto))
        tiempo_ms = round((time.time() - inicio) * 1000)
        
        if result == 0:
            return CheckResult(estado='up', tiempo_respuesta_ms=tiempo_ms)
        else:
            return CheckResult(
                estado='down',
                tiempo_respuesta_ms=None,
                mensaje_error=f'No se puede establecer la conexión con {host.ip_address}:{host.puerto}'
            )
            
    except socket.timeout:
        return CheckResult(
            estado='timeout',
            tiempo_respuesta_ms=None,
            mensaje_error=f'Timeout al conectar con {host.ip_address}:{host.puerto}'
        )
    
    except OSError as e:
        return CheckResult(
            estado='down',
            tiempo_respuesta_ms=None,
            mensaje_error=f'Error al comprobar el puerto en {host.ip_address}:{host.puerto}: {e}'
        )
        
    finally:
        sock.close()
    
