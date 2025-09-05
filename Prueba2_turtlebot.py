from web3 import Web3
import json
import threading
import time

w3 = Web3(Web3.HTTPProvider('https://sepolia.infura.io/v3/e9d80de6f181419889239aea70a83424'))
contract_abi=json.load(open('Storage6.json'))
# Cuenta que ejecutará la transacción
caller = '0xa7c97deF5bB99790Ad1cAe959dB33A7b94A37D77'
private_key = '11ce59033e4f1909d2637c9e2cf3badee1e288a509d0552065c1738219bdf308'
# Dirección del contrato
raw_address = "0x26c22a3d74d328dfd62eb63ad0bb4f866d045680"
contract_address = w3.to_checksum_address(raw_address)
# Instancia del contrato
contract = w3.eth.contract(address=contract_address, abi=contract_abi)

# ==== FUNCIONES DEL CONTRATO ====
def set_turtlebot_info():
    name = input("Nombre del Turtlebot: ")
    identifier = int(input("Identificador numérico: "))
    description = input("Descripción: ")

    # Construccion de la transacción
    nonce = w3.eth.get_transaction_count(caller)
    transaction = contract.functions.setTurtlebotInfo(name, identifier, description).build_transaction({
        'chainId': w3.eth.chain_id,
        'gas': 300000,
        'gasPrice': w3.eth.gas_price,
        'nonce': nonce,
    })
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)

    print(f"      🚀 Transacción enviada: {tx_hash.hex()}")
    print("      ⏳ Esperando confirmación...")
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    if tx_receipt.status == 1:
        print(f"      ✅ Transacción confirmada en el bloque {tx_receipt.blockNumber}")
        print(f"         Gas usado: {tx_receipt.gasUsed}")          
    else:
        print("      ❌ Transacción falló")

def add_coordinate():
    title = input("Título de la coordenada: ")
    x = int(input("X (mm): "))
    y = int(input("Y (mm): "))
    theta = int(input("Theta (mrad): "))

    # Construccion de la transacción
    nonce = w3.eth.get_transaction_count(caller)
    transaction = contract.functions.setCoordinate(title, x, y, theta).build_transaction({
        'chainId': w3.eth.chain_id,
        'gas': 300000,
        'gasPrice': w3.eth.gas_price,
        'nonce': nonce,
    })
    signed_txn = w3.eth.account.sign_transaction(transaction, private_key=private_key)
    tx_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)

    print(f"      🚀 Transacción enviada: {tx_hash.hex()}")
    print("      ⏳ Esperando confirmación...")
    tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
    if tx_receipt.status == 1:
        print(f"      ✅ Coordenada registrada")
        print(f"      ✅ Transacción confirmada en el bloque {tx_receipt.blockNumber}")
        print(f"         Gas usado: {tx_receipt.gasUsed}")          
    else:
        print("      ❌ Transacción falló")

def get_coordinate(coord_id):
    result = contract.functions.getCoordinate(coord_id).call()
    return {
        "id": result[0],
        "title": result[1],
        "x": result[2],
        "y": result[3],
        "theta": result[4]
    }

def get_all_ids():
    ids = contract.functions.getAllIds().call()
    print("🗂️ IDs guardados:", ids)
    return ids

# ==== COMPARACIÓN AUTOMÁTICA (Solo en Python) ====
def run_comparison():
    ids = get_all_ids()
    if not ids:
        print("⚠️ No hay coordenadas registradas en el contrato.")
        return

    stops = 0
    total = len(ids)

    for coord_id in ids:
        expected = get_coordinate(coord_id)
        print(f"\n➡️ Esperando coordenada ID {coord_id}: "
              f"(X={expected['x']}, Y={expected['y']}, Θ={expected['theta']})")

        # Simular cada 3 segundos
        time.sleep(3)
        print("👉 Ingresa la coordenada actual del Turtlebot:")
        x = int(input("X (mm): "))
        y = int(input("Y (mm): "))
        theta = int(input("Theta (mrad): "))

        if x == expected["x"] and y == expected["y"] and theta == expected["theta"]:
            print("✅ Coincidencia confirmada.")
        else:
            stops += 1
            print("⚠️ Coordenada incorrecta. El Turtlebot se detuvo.")
            print(f"   Esperado: (X={expected['x']}, Y={expected['y']}, Θ={expected['theta']})")
            print(f"   Actual:   (X={x}, Y={y}, Θ={theta})")

            confirm = input("¿Reanudar Turtlebot? (s/n): ")
            if confirm.lower() != "s":
                print("⏹️ Ejecución cancelada por el usuario.")
                return

    # Reporte final solo en consola
    final = expected  # última coordenada
    print("\n🏁 --- REPORTE FINAL ---")
    print(f"   Número de paradas: {stops}")
    print(f"   Total de coordenadas: {total}")
    print(f"   Última posición: X={final['x']} mm, Y={final['y']} mm, Θ={final['theta']} mrad")
    if stops == 0:
        print("   ✅ El Turtlebot llegó a su destino sin errores.")
    else:
        print("   ⚠️ El Turtlebot llegó, pero con paradas durante el recorrido.")
    print("------------------------\n")


def listen_events():
    # Crear filtros para cada evento del contrato
    turtlebot_configured_filter = contract.events.TurtlebotConfigured.create_filter(from_block="latest")
    coordinate_saved_filter = contract.events.CoordinateSaved.create_filter(from_block="latest")

    print("⏳ Escuchando eventos del contrato...")

    while True:
        # Evento de configuración del Turtlebot
        for event in turtlebot_configured_filter.get_new_entries():
            print(f"   --------------------------------------------------------------")
            print("🤖 Evento TurtlebotConfigured detectado:")
            print(f"   Nombre: {event['args']['name']}")
            print(f"   ID: {event['args']['identifier']}")
            print(f"   Descripción: {event['args']['description']}")
            print(f"   --------------------------------------------------------------")

        # Evento de coordenada guardada
        for event in coordinate_saved_filter.get_new_entries():
            print(f"   --------------------------------------------------------------")
            print("📌 Evento CoordinateSaved detectado:")
            print(f"   ID: {event['args']['id']}")
            print(f"   Título: {event['args']['title']}")
            print(f"   Coordenadas: X={event['args']['x_mm']} mm, Y={event['args']['y_mm']} mm, Θ={event['args']['theta_mrad']} mrad")
            print(f"   --------------------------------------------------------------")

        time.sleep(5)

# ==== MENÚ INTERACTIVO ====
def menu():
    while True:
        time.sleep(6)
        print("\n=== MENÚ ===")
        print("1. Configurar Turtlebot")
        print("2. Agregar coordenada")
        print("3. Consultar coordenada por ID")
        print("4. Listar todos los IDs")
        print("5. Ejecutar prueba de comparación automática")
        print("6. Salir")
        opcion = input("Selecciona una opción: ")

        if opcion == "1":
            set_turtlebot_info()
        elif opcion == "2":
            add_coordinate()
        elif opcion == "3":
            coord_id = int(input("ID de la coordenada: "))
            print(get_coordinate(coord_id))
        elif opcion == "4":
            get_all_ids()
        elif opcion == "5":
            run_comparison()
        elif opcion == "6":
            print("👋 Saliendo...")
            break
        else:
            print("❌ Opción inválida")

if __name__ == "__main__":
    # Lanzar hilo para escuchar eventos
    event_thread = threading.Thread(target=listen_events, daemon=True)
    event_thread.start()

    if w3.is_connected():
        print("✅ Conectado a la blockchain")
        menu()
    else:
        print("❌ No se pudo conectar a la blockchain")