import time
import requests

MAIN_API_URL = "http://main-api:8000"

def process_orders():
    print("Ресторан запущен. Начинаю опрос новых заказов...", flush=True)
    while True:
        try:
            response = requests.get(f"{MAIN_API_URL}/orders/", params={"status": "new"})
            
            if response.status_code == 200:
                orders = response.json()
                
                if orders:
                    for order in orders:
                        order_id = order["id"]
                        print(f"Получен новый заказ #{order_id} на сумму {order['total_price']} руб.", flush=True)
                        
                        patch_response = requests.patch(
                            f"{MAIN_API_URL}/orders/{order_id}/status",
                            params={"new_status": "accepted"}
                        )
                        
                        if patch_response.status_code == 200:
                            print(f"Заказ #{order_id} успешно принят в работу!", flush=True)
                        else:
                            print(f"Ошибка при обновлении заказа #{order_id}: {patch_response.text}", flush=True)
            else:
                print(f"Ошибка при получении заказов: {response.status_code}", flush=True)
                
        except requests.exceptions.RequestException as e:
            print(f"Главный API еще не готов или недоступен: {e}", flush=True)
            
        time.sleep(5)

# Просто запускаем функцию, когда контейнер стартует
process_orders()