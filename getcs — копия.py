from playwright.sync_api import sync_playwright
import json
import base64
from colorama import init, Fore, Style
import time

init(autoreset=True)

def select_correct_answers(page, correct_answers):
    """Выбираем один или несколько правильных ответов на странице"""
    try:
        # Ждем появления кнопок с вариантами
        page.wait_for_selector('button.js__btn-variant', state='visible')
        
        # Находим все кнопки с вариантами
        buttons = page.query_selector_all('button.js__btn-variant')
        found = False

        for correct_text in correct_answers:
            for button in buttons:
                text = button.inner_text().strip()
                if text == correct_text.strip():
                    # Подсвечиваем кнопку зеленым
                    button.evaluate("""
                        element => {
                            element.style.backgroundColor = 'lightgreen';
                            element.style.border = '2px solid darkgreen';
                        }
                    """)
                    # Кликаем на правильный ответ
                    button.click()
                    print(Fore.GREEN + f"Выбран правильный ответ: {text}")
                    time.sleep(0.5)  # Небольшая задержка для визуализации
                    found = True

        if not found:
            print(Fore.RED + f"Не найдено ни одного варианта из: {correct_answers}")
        return found
        
    except Exception as e:
        print(Fore.RED + f"Ошибка при выборе ответа: {e}")
        return False

def getcourse_monitor(url):
    p = sync_playwright().start()
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    def log(message, color=Fore.WHITE):
        print(f"{color}{message}{Style.RESET_ALL}")

    def log_response(response):
        if "testing?id=" in response.url:
            try:
                data = response.json()
                
                if data.get("data", {}).get("resultHash"):
                    decoded = base64.b64decode(data["data"]["resultHash"]).decode('utf-8')
                    parsed = json.loads(decoded)
                    variants = parsed.get("question", {}).get("variants", [])
                    
                    # Собираем все правильные ответы
                    correct_answers = [
                        v["value"] for v in variants if v.get("is_right") == 1
                    ]
                    
                    if correct_answers:
                        log(f"\nПравильные ответы: {correct_answers}", Fore.GREEN)
                        # Выбираем их на странице
                        select_correct_answers(page, correct_answers)
                    else:
                        log("\nНе найден правильный вариант", Fore.YELLOW)
                    
            except Exception as e:
                log(f"Ошибка: {e}", Fore.RED)

    page.on("response", log_response)
    
    try:
        page.goto(url, timeout=15000)
        log("\nОжидание вопросов... Нажмите Ctrl+C для выхода", Fore.MAGENTA)
        
        # Дополнительное ожидание для AJAX-загрузки
        page.wait_for_timeout(3000)
        
        while True:
            page.wait_for_timeout(1000)
            
    except KeyboardInterrupt:
        log("\nЗавершение работы...", Fore.RED)
    finally:
        browser.close()

if __name__ == "__main__":
    getcourse_monitor("https://irbis-edu.getcourse.ru")
