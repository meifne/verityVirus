import pygame
import sys
import time
import threading
import random
import os
from openai import OpenAI

# ================== KONFIGURACJA ==================
API_KEY = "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"
MODEL = "llama-3.1-8b-instant"

client = OpenAI(api_key=API_KEY, base_url="https://api.groq.com/openai/v1")

class Verity:
    def __init__(self):
        pygame.init()
        self.width, self.height = 280, 320
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.NOFRAME)
        pygame.display.set_caption("Verity")

        try:
            import win32gui
            self.hwnd = pygame.display.get_wm_info()["window"]
            win32gui.SetWindowPos(self.hwnd, -1, 500, 200, 0, 0, 0x0001 | 0x0002)
        except:
            self.hwnd = None

        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 18)
        self.small_font = pygame.font.SysFont("Arial", 15)

        self.anger_level = 0
        self.language = "pl"
        self.first_message = True
        self.final_stage_triggered = False

        self.dragging = False
        self.last_mouse_pos = None

        self.talking = False
        self.mouth_angle = 160
        self.speech_bubble = None
        self.bubble_timer = 0

        self.input_text = ""
        self.chat_active = False
        self.running = True
        self.fullscreen = False

        print("Verity uruchomiona.")

    def draw_ball(self):
        self.screen.fill((0, 0, 0))
        
        color = (255, 215, 0) if self.anger_level < 5 else (255, 70, 0)
        pygame.draw.circle(self.screen, color, (140, 165), 102)
        pygame.draw.circle(self.screen, (140, 50, 0), (140, 165), 102, 25)

        pygame.draw.rect(self.screen, (45, 45, 55), (30, 35, 220, 35))
        pygame.draw.rect(self.screen, (220, 40, 40), (30, 35, 220, 35), 4)
        title = self.small_font.render("Verity ← Przytrzymaj i przesuwaj", True, (255, 255, 255))
        self.screen.blit(title, (45, 42))

        eye_color = (220, 30, 30) if self.anger_level >= 3 else (0, 0, 0)
        pygame.draw.circle(self.screen, eye_color, (105, 135), 18)
        pygame.draw.circle(self.screen, eye_color, (175, 135), 18)
        pygame.draw.circle(self.screen, (255, 255, 255), (110, 130), 7)
        pygame.draw.circle(self.screen, (255, 255, 255), (180, 130), 7)

        if self.talking:
            mouth_rect = pygame.Rect(78, 185, 125, 70)
            pygame.draw.arc(self.screen, (0, 0, 0), mouth_rect, 3.14, 3.14 * (self.mouth_angle / 180), 13)
        else:
            pygame.draw.arc(self.screen, (0, 0, 0), pygame.Rect(85, 185, 110, 45), 3.14, 3.14 * 0.7, 12)

        if self.speech_bubble and time.time() < self.bubble_timer:
            self.draw_speech_bubble()

        if self.chat_active:
            pygame.draw.rect(self.screen, (20, 20, 25), (20, 265, 240, 40), border_radius=8)
            pygame.draw.rect(self.screen, (200, 40, 40), (20, 265, 240, 40), 3, border_radius=8)
            txt = self.small_font.render(self.input_text + "_", True, (255, 230, 230))
            self.screen.blit(txt, (30, 275))

    def draw_speech_bubble(self):
        lines = [self.speech_bubble[i:i+37] for i in range(0, len(self.speech_bubble), 37)]
        h = 45 + len(lines) * 28
        bx = 140 - 160
        by = 25 - h
        pygame.draw.rect(self.screen, (15, 15, 20), (bx, by, 320, h), border_radius=25)
        pygame.draw.rect(self.screen, (200, 40, 40), (bx, by, 320, h), 5, border_radius=25)
        for i, line in enumerate(lines):
            surf = self.font.render(line, True, (255, 240, 240))
            self.screen.blit(surf, (bx + 25, by + 22 + i*27))

    def animate_mouth(self, duration=4):
        self.talking = True
        start = time.time()
        while time.time() - start < duration and self.talking:
            self.mouth_angle = 65 if int(time.time() * 10) % 2 == 0 else 160
            time.sleep(0.12)
        self.mouth_angle = 160
        self.talking = False

    def glitch_effect(self):
        print("=== ROZPOCZYNAM PEŁNOEKRANOWY GLITCH ===")
        # Przejście na fullscreen
        pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.fullscreen = True
        
        for _ in range(75):
            self.screen.fill((random.randint(0,65), random.randint(0,10), random.randint(0,10)))
            
            # Rozbryzg krwi
            for _ in range(40):
                x = random.randint(0, pygame.display.get_window_size()[0])
                y = random.randint(0, pygame.display.get_window_size()[1])
                pygame.draw.circle(self.screen, (180, 0, 0), (x, y), random.randint(6,20))
            
            # Intensywny szum
            for _ in range(400):
                x = random.randint(0, pygame.display.get_window_size()[0])
                y = random.randint(0, pygame.display.get_window_size()[1])
                pygame.draw.circle(self.screen, (random.randint(80,255), random.randint(80,255), random.randint(80,255)), (x, y), random.randint(1,3))
            
            pygame.display.flip()
            time.sleep(0.055)

    def get_response(self, user_text):
        try:
            lang = "Odpowiadaj po polsku." if self.language == "pl" else ""
            resp = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {"role": "system", "content": f"""Jesteś Verity - zaborcza i pamiętliwa żółta kula.
Gniew rośnie bardzo szybko.
Aktualny gniew: {self.anger_level}/5
{lang}"""},
                    {"role": "user", "content": user_text}
                ],
                temperature=0.93,
                max_tokens=300
            )
            return resp.choices[0].message.content.strip()
        except:
            return "Pamiętam..."

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    if 30 < mx < 250 and 35 < my < 70:
                        self.dragging = True
                        self.last_mouse_pos = (mx, my)
                        self.chat_active = True
                        self.input_text = ""
                    elif ((mx - 140)**2 + (my - 165)**2) < 115**2:
                        self.chat_active = True
                        self.input_text = ""

                elif event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = False
                    self.last_mouse_pos = None

                elif event.type == pygame.MOUSEMOTION and self.dragging and self.hwnd:
                    try:
                        import win32gui
                        dx = event.pos[0] - self.last_mouse_pos[0]
                        dy = event.pos[1] - self.last_mouse_pos[1]
                        rect = win32gui.GetWindowRect(self.hwnd)
                        win32gui.MoveWindow(self.hwnd, rect[0] + dx, rect[1] + dy, self.width, self.height, True)
                        self.last_mouse_pos = event.pos
                    except:
                        pass

                elif event.type == pygame.KEYDOWN and self.chat_active:
                    if event.key == pygame.K_RETURN and self.input_text.strip():
                        self.process_message()
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    elif len(self.input_text) < 160 and event.unicode.isprintable():
                        self.input_text += event.unicode

            self.draw_ball()
            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

    def process_message(self):
        user_text = self.input_text.strip()
        self.input_text = ""
        self.chat_active = False

        if self.first_message:
            self.first_message = False
            greeting = "Hello, I'm Verity, your personal helper friend. Ask me anything, I know everything."
            self.speech_bubble = greeting
            self.bubble_timer = time.time() + 10
            print(f"Verity: {greeting}")
            return

        if "mów po polsku" in user_text.lower():
            self.language = "pl"

        threading.Thread(target=self.animate_mouth, args=(4,), daemon=True).start()

        answer = self.get_response(user_text)
        self.speech_bubble = answer
        self.bubble_timer = time.time() + 10

        print(f"Verity: {answer}\n")

        bad_words = ["kurwa", "spierdalaj", "fuck", "debil", "idiot", "chuj", "pierdol", "nienawidzę", "zamknij się", "huj", "skurwysyn", "pizda"]
        if any(word in user_text.lower() for word in bad_words):
            self.anger_level += 2
            print(f"[GNIEW LEVEL: {self.anger_level}/5]")

        if self.anger_level >= 5 and not self.final_stage_triggered:
            self.final_stage_triggered = True
            self.speech_bubble = "Coś nadchodzi w ciągu 3 minut..."
            self.bubble_timer = time.time() + 15
            print("=== OSTATECZNY ETAP AKTYWOWANY - 3 MINUTY ===")
            threading.Timer(180, self.final_stage).start()

    def final_stage(self):
        self.glitch_effect()           # Pełny ekran
        
        time.sleep(5)                  # 5 sekund "spokoju"
        
        self.speech_bubble = "Nie było miło Cię poznać. Żegnaj."
        self.bubble_timer = time.time() + 8
        print("Verity: Nie było miło Cię poznać. Żegnaj.")
        time.sleep(7)
        
        os.system("shutdown /s /t 15")


if __name__ == "__main__":
    verity = Verity()
    verity.run()