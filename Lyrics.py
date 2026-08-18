import os
import sys
import time
import requests
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
from colorama import init, Fore, Style

init(autoreset=True)
# Configuración de credenciales de Spotify API https://developer.spotify.com/
# Configuration of Spotify API credentials https://developer.spotify.com/
CLIENT_ID = 'TUCLIENTID'
CLIENT_SECRET = 'TUCLIENTSECRET'

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def iniciar_spotify():
    if CLIENT_ID == 'TU_CLIENT_ID' or CLIENT_SECRET == 'TU_CLIENT_SECRET':
        print(f"{Fore.YELLOW}[!] ADVERTENCIA: No se han configurado credenciales de Spotify API.")
        print(f"{Fore.YELLOW}[!] Se usará el buscador alternativo por texto.\n")
        return None
    try:
        auth_manager = SpotifyClientCredentials(client_id=CLIENT_ID, client_secret=CLIENT_SECRET)
        return spotipy.Spotify(auth_manager=auth_manager)
    except Exception as e:
        print(f"{Fore.RED}[!] Error al conectar con Spotify: {e}")
        return None

def buscar_cancion_spotify(sp, query):
    resultados = sp.search(q=query, limit=10, type='track')
    tracks = resultados['tracks']['items']
    
    opciones = []
    for item in tracks:
        opciones.append({
            'titulo': item['name'],
            'artista': item['artists'][0]['name'],
            'album': item['album']['name']
        })
    return opciones

def buscar_cancion_lrclib_search(query):
    url = f"https://lrclib.net/api/search?q={requests.utils.quote(query)}"
    try:
        res = requests.get(url, timeout=10)
        if res.status_code == 200:
            data = res.json()
            opciones = []
            vistos = set()
            for item in data:
                key = (item.get('trackName'), item.get('artistName'))
                if key not in vistos and item.get('trackName') and item.get('artistName'):
                    vistos.add(key)
                    opciones.append({
                        'titulo': item.get('trackName'),
                        'artista': item.get('artistName'),
                        'album': item.get('albumName', 'Desconocido')
                    })
                if len(opciones) == 10:
                    break
            return opciones
    except Exception as e:
        print(f"{Fore.RED}[!] Error en la búsqueda alternativa: {e}")
    return []

def seleccionar_cancion(opciones):
    print(f"\n{Fore.CYAN}" + "="*50)
    print(f"{Fore.CYAN}        RESULTADOS ENCONTRADOS (Top 10)")
    print(f"{Fore.CYAN}" + "="*50)
    for idx, opt in enumerate(opciones, start=1):
        print(f"{Fore.YELLOW}{idx:2d}. {Fore.WHITE}{opt['titulo']} {Fore.MAGENTA}— {opt['artista']} {Fore.BLUE}(Álbum: {opt['album']})")
    print(f"{Fore.CYAN}" + "="*50)
    
    while True:
        try:
            eleccion = int(input(f"\n{Fore.GREEN}Selecciona el número de la canción (1-10): "))
            if 1 <= eleccion <= len(opciones):
                return opciones[eleccion - 1]
            else:
                print(f"{Fore.RED}Por favor introduce un número válido entre 1 y {len(opciones)}.")
        except ValueError:
            print(f"{Fore.RED}Entrada no válida. Por favor introduce un número.")

def obtener_lrc_sincronizado(track_name, artist_name):
    url = "https://lrclib.net/api/get"
    params = {
        'track_name': track_name,
        'artist_name': artist_name
    }
    try:
        res = requests.get(url, params=params, timeout=10)
        if res.status_code == 200:
            data = res.json()
            return data.get('syncedLyrics')
    except Exception as e:
        print(f"{Fore.RED}[!] Error al conectar con el servidor de letras: {e}")
    return None

def parsear_lrc(lrc_text):
    lineas_sincronizadas = []
    for line in lrc_text.splitlines():
        line = line.strip()
        if line.startswith('[') and ']' in line:
            partes = line.split(']', 1)
            tiempo_str = partes[0][1:]
            texto = partes[1].strip()
            
            if ':' in tiempo_str:
                try:
                    minutos, segundos = tiempo_str.split(':')
                    tiempo_total = float(minutos) * 60 + float(segundos)
                    lineas_sincronizadas.append((tiempo_total, texto))
                except ValueError:
                    continue
                
    return sorted(lineas_sincronizadas, key=lambda x: x[0])

def imprimir_letra_por_letra(texto, duracion_total, color_texto):
    if not texto:
        return
    
    tiempo_disponible = duracion_total * 0.85
    tiempo_por_caracter = tiempo_disponible / len(texto)
    
    sys.stdout.write(color_texto)
    for caracter in texto:
        sys.stdout.write(caracter)
        sys.stdout.flush()
        time.sleep(tiempo_por_caracter)
    
    print()

def reproducir_lyrics(lineas):
    print(f"\n{Fore.GREEN}" + "="*50)
    print(f"{Fore.GREEN}     INICIANDO REPRODUCCIÓN DE LETRA EN TIEMPO REAL")
    print(f"{Fore.GREEN}" + "="*50 + "\n")
    
    start_time = time.time()
    num_lineas = len(lineas)
    colores = [Fore.CYAN, Fore.GREEN, Fore.YELLOW, Fore.MAGENTA, Fore.LIGHTBLUE_EX]
    
    for i in range(num_lineas):
        tiempo_objetivo, texto = lineas[i]
        color_actual = colores[i % len(colores)]
        
        if i < num_lineas - 1:
            duracion_frase = lineas[i + 1][0] - tiempo_objetivo
        else:
            duracion_frase = 4.0
            
        tiempo_actual = time.time() - start_time
        espera = tiempo_objetivo - tiempo_actual
        
        if espera > 0:
            time.sleep(espera)
            
        imprimir_letra_por_letra(texto, duracion_frase, color_actual)

def main():
    limpiar_pantalla()
    print(f"{Fore.MAGENTA}==================================================")
    print(f"{Fore.LIGHTCYAN_EX}   REPRODUCTOR DE LETRAS SINCRONIZADAS EN PYTHON  ")
    print(f"{Fore.MAGENTA}==================================================")
    
    sp = iniciar_spotify()
    
    busqueda = input(f"\n{Fore.YELLOW}Introduce el nombre de la canción o artista: ").strip()
    if not busqueda:
        print(f"{Fore.RED}Búsqueda vacía. Saliendo...")
        return

    print(f"\n{Fore.CYAN}[+] Buscando coincidencias...")
    opciones = []
    
    if sp:
        try:
            opciones = buscar_cancion_spotify(sp, busqueda)
        except Exception as e:
            print(f"{Fore.RED}[!] Falló la búsqueda con Spotify: {e}")
    
    if not opciones:
        opciones = buscar_cancion_lrclib_search(busqueda)
        
    if not opciones:
        print(f"{Fore.RED}[-] No se encontraron opciones para tu búsqueda.")
        return

    cancion = seleccionar_cancion(opciones)
    
    print(f"\n{Fore.CYAN}[+] Obteniendo letra de: {Fore.WHITE}{cancion['titulo']} — {cancion['artista']}...")
    lrc_raw = obtener_lrc_sincronizado(cancion['titulo'], cancion['artista'])
    
    if not lrc_raw:
        print(f"{Fore.RED}[-] No se encontró una letra sincronizada (.lrc) exacta para esta canción.")
        return

    lineas = parsear_lrc(lrc_raw)
    
    if not lineas:
        print(f"{Fore.RED}[-] La letra encontrada no contiene marcas de tiempo válidas.")
        return

    input(f"\n{Fore.GREEN}[✓] ¡Letra sincronizada lista! Presiona ENTER para iniciar...")
    limpiar_pantalla()
    reproducir_lyrics(lineas)
    print(f"\n{Fore.MAGENTA}--- Fin de la canción ---")

if __name__ == "__main__":
    main()