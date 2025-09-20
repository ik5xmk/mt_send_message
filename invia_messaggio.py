#!/usr/bin/env python3
import argparse
import time
import sys
from meshtastic import tcp_interface

def output(msg):
    print(f"{msg}")

def send_message(ip, text, destination=None):
    """ Invia un messaggio tramite TCP a un dispositivo Meshtastic. """

    # Connessione TCP (porta fissa 4403)
    output(f"Connessione a Meshtastic {ip}:4403 ...")
    try:
        iface = tcp_interface.TCPInterface(hostname=ip)
    except Exception as e:
        output(f"Errore connessione: {e}")
        return False
    output("Connessione stabilita.")
    time.sleep(3)  # un po' di tempo per ricevere info dal nodo

    try:
        long_name = iface.getLongName()
        short_name = iface.getShortName()
        output(f"Connesso a nodo locale: {long_name} ({short_name})")
    except Exception as e:
        output(f"Errore ottenendo info nodo locale: {e}")


    # destinazione
    dest_node = None
    channel_index = None
    if destination:
        if isinstance(destination, str) and destination.startswith("!") and len(destination) == 9:
            dest_node = destination
            output(f"Destinatario → nodo: {dest_node}")
        elif destination.isdigit():
            channel_index = int(destination)
            output(f"Destinatario → canale: {channel_index}")
        else:
            output(f"Formato destinatario non valido: {destination}")
            iface.close()
            return False
    else:
        output("Nessun destinatario specificato → broadcast canale predefinito")

    # Invio messaggio
    output(f"Invio messaggio: {text}")
    try:
        if dest_node:
            iface.sendText(text, destinationId=dest_node)
        elif channel_index is not None:
            iface.sendText(text, channelIndex=channel_index)
        else:
            iface.sendText(text)
    except Exception as e:
        output(f"Errore invio messaggio: {e}")
        iface.close()
        return False

    output("Messaggio inviato correttamente.")
    time.sleep(0.5)

    # Chiudi connessione
    output("Chiusura interfaccia TCP.")
    iface.close()
    return True

def main():
    parser = argparse.ArgumentParser(description="Invia messaggi tramite Meshtastic via TCP")
    parser.add_argument("--ip", "-i", help="Indirizzo IP del dispositivo Meshtastic", required=True)
    parser.add_argument("--text", "-t", help="Testo del messaggio", required=True)
    parser.add_argument("--dest", "-d", help="Nodo (!abcdef12) oppure canale (numero)", default=None)
    args = parser.parse_args()

    success = send_message(args.ip, args.text, destination=args.dest)
    if not success:
        print("Invio fallito", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
