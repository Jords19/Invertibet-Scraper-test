import requests
import json
import time
from datetime import datetime

def obtener_datos_api(session):
    """Obtiene el feed principal de los partidos de La Liga Española."""
    url_api = 'https://1xbet.pe/service/LineFeed/Get1x2_VZip'
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/151.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'X-Language': 'es_ES',
        'Referer': 'https://1xbet.pe/es/line/football/127733-spain-la-liga',
        'Origin': 'https://1xbet.pe',
        'Connection': 'keep-alive',
        'sec-ch-ua-platform': '"Windows"',
        'sec-ch-ua-mobile': '?0'
    }
    
    params = {
        'champs': '127733',
        'count': '50',
        'lng': 'es',
        'mode': '4',
        'country': '145',
        'partner': '368',
        'getEmpty': 'true',
        'virtualSports': 'true',
    }
    
    try:
        response = session.get(url_api, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error en endpoint principal: {e}")
        return None

def obtener_detalle_partido(session, partido_id):
    """Consulta el endpoint detallado para extraer mercados especificos que han sido omitidos."""
    url_game = 'https://1xbet.pe/service/LineFeed/GetGameZip'
    params = {'id': partido_id, 'lng': 'es', 'isSubGames': 'true'}
    
    try:
        response = session.get(url_game, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'Value' in data and 'E' in data['Value']:
                return data['Value']['E']
    except Exception as e:
        print(f"Error al obtener detalle del partido {partido_id}: {e}")
    return []

def mapear_cuotas(eventos, cuotas_dict):
    """Asigna los valores de las cuotas basándose en los identificadores T y P."""
    for evento in eventos:
        tipo = evento.get('T')   
        cuota = evento.get('C')  
        param = evento.get('P')  

        if tipo == 1: cuotas_dict['1X2']['Local'] = cuota
        elif tipo == 2: cuotas_dict['1X2']['Empate'] = cuota
        elif tipo == 3: cuotas_dict['1X2']['Visita'] = cuota
        
        elif tipo == 9 and param == 2.5: cuotas_dict['Over_Under_2.5']['Over'] = cuota
        elif tipo == 10 and param == 2.5: cuotas_dict['Over_Under_2.5']['Under'] = cuota
        
        elif tipo == 180: cuotas_dict['BTTS']['Si'] = cuota
        elif tipo == 181: cuotas_dict['BTTS']['No'] = cuota

def procesar_partidos(session, data):
    """Filtra y estructura los primeros 10 partidos válidos y futuros."""
    partidos_procesados = []
    tiempo_actual = time.time()
    
    if not data or 'Value' not in data:
        print("Datos inválidos o vacíos en la respuesta.")
        return partidos_procesados

    for partido in data['Value']:
        if len(partidos_procesados) == 10:
            break
            
        timestamp = partido.get('S', 0)
        
        # Omitir eventos en curso o finalizados
        if timestamp < tiempo_actual:
            continue

        partido_id = partido.get('I')
        local = partido.get('O1', 'Local Desconocido')
        visita = partido.get('O2', 'Visita Desconocido')
        
        dt = datetime.fromtimestamp(timestamp)
        fecha = dt.strftime('%Y-%m-%d')
        hora = dt.strftime('%H:%M')

        cuotas = {
            '1X2': {'Local': None, 'Empate': None, 'Visita': None},
            'Over_Under_2.5': {'Over': None, 'Under': None},
            'BTTS': {'Si': None, 'No': None}
        }

        # Procesamiento inicial desde el feed principal
        mapear_cuotas(partido.get('E', []), cuotas)

        # recuperar línea 2.5 si no figura en el resumen
        if cuotas['Over_Under_2.5']['Over'] is None or cuotas['Over_Under_2.5']['Under'] is None:
            eventos_completos = obtener_detalle_partido(session, partido_id)
            mapear_cuotas(eventos_completos, cuotas)

        partidos_procesados.append({
            'partido': f"{local} vs {visita}",
            'fecha': fecha,
            'hora': hora,
            'cuotas': cuotas
        })
        
    return partidos_procesados

def guardar_json(datos, archivo='la_liga_1xbet.json'):
    """Exporta los resultados a formato JSON."""
    try:
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(datos, f, ensure_ascii=False, indent=4)
        print(f"✅ Extracción exitosa. {len(datos)} partidos procesados y guardados en '{archivo}'.")
    except Exception as e:
        print(f"Error en la escritura del archivo JSON: {e}")

if __name__ == '__main__':
    # Inicialización de sesión HTTP para el manejo automático de cookies
    sesion_http = requests.Session()
    
    # Request inicial para establecer cookies de origen
    sesion_http.get('https://1xbet.pe/es/', headers={'User-Agent': 'Mozilla/5.0'})
    time.sleep(1)
    
    datos_crudos = obtener_datos_api(sesion_http)
    
    if datos_crudos:
        resultados = procesar_partidos(sesion_http, datos_crudos)
        if resultados:
            guardar_json(resultados)
        else:
            print("No se encontraron partidos futuros disponibles con los criterios actuales.")