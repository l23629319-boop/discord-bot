import discord
from discord.ext import commands
import asyncio
import threading
import sys
import os
import time
import json
import random
import re
import urllib.request

# ================= НАСТРОЙКИ =================
AFK_CHANNEL_ID = 1576665251800420364
LOG_CHANNEL_ID = 1576929935094845490
QUIZ_CHANNEL_ID = 1576665249392893985
TIMEOUT_MINUTES = 10
PING_INTERVAL_MINUTES = 10
QUIZ_INTERVAL_MINUTES = 1800
ANSWER_TIMEOUT = 60
ROLE_PICK_TIMEOUT = 60          # сколько секунд ждём номера ролей после списка
SCORES_FILE = "scores.json"
BOT_OWNER = "fords228"          # твой аккаунт: команды доступны всегда
OWNER_SIGNATURE = "Owner"       # подпись в конце сообщений !всечаты
WATERMARK = "ALGOTOVGAME"       # подпись в правом нижнем углу консоли

# --- ТОКЕН И ПАРОЛЬ: ЧИТАЮТСЯ ИЗ ПЕРЕМЕННЫХ ОКРУЖЕНИЯ ХОСТИНГА ---
# На хостинге создай переменные: DISCORD_TOKEN и BOT_PASSWORD (=141211)
DISCORD_TOKEN = os.environ.get("DISCORD_TOKEN")
BOT_PASSWORD = os.environ.get("BOT_PASSWORD", "141211")

# --- ЗАПАСНОЙ СПИСОК КАНАЛОВ (настоящий подтянется с сервера при запуске) ---
DEFAULT_CHANNELS = [
    ("📜", "Правила",        1576665249392893983),
    ("ℹ️", "Информация",     1576665249392893984),
    ("🎭", "Роли",           1576665249392893986),
    ("⚠️", "Предупреждения", 1576665249392893987),
    ("🎉", "Развлечения",    1576665249392893988),
]
CHANNELS = list(DEFAULT_CHANNELS)
# =============================================

# --- ЦВЕТА (объявлены В НАЧАЛЕ — используются везде выше, важен порядок!) ---
COLORS = ["\033[96m", "\033[95m", "\033[93m", "\033[94m", "\033[92m"]
RESET = "\033[0m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
BOLD = "\033[1m"

# Есть ли живая консоль (на хостинге её нет — интерактив пропускаем)
INTERACTIVE = sys.stdin.isatty()

# --- БАННЕРЫ ---
LETTERS = {
    'W': ["█     █", "█  █  █", "█  █  █", "█  █  █", "██   ██"],
    'E': ["███████", "█      ", "████   ", "█      ", "███████"],
    'L': ["█      ", "█      ", "█      ", "█      ", "███████"],
    'C': [" ██████", "█      ", "█      ", "█      ", " ██████"],
    'O': [" █████ ", "█     █", "█     █", "█     █", " █████ "],
    'M': ["█     █", "██   ██", "█ █ █ █", "█     █", "█     █"],
    'A': [" █████ ", "█     █", "███████", "█     █", "█     █"],
    'G': [" █████ ", "█     █", "█  ███ ", "█     █", " █████ "],
    'T': ["███████", "   █   ", "   █   ", "   █   ", "   █   "],
    'V': ["█     █", "█     █", "█     █", " █   █ ", "  ███  "],
}

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def term_size():
    try:
        return os.get_terminal_size()
    except OSError:
        return 80, 24

def render_word(seq):
    columns, _ = term_size()
    rows = []
    for i in range(5):
        row = "  ".join(LETTERS[ch][i] for ch in seq)
        rows.append(row.center(columns))
    return "\n".join(rows)

def center_vertical(extra_lines=12):
    _, lines = term_size()
    pad = max(0, (lines - extra_lines) // 2)
    return "\n" * pad

def watermark():
    """ALGOTOVGAME в правом нижнем углу консоли."""
    columns, _ = term_size()
    print((CYAN + BOLD + WATERMARK + RESET).rjust(columns))

def banner_show(word, cycles=2, letter_delay=0.3, shimmer_delay=0.35):
    decos = ("✨", "🌟", "⭐", "✨")
    for k in range(1, len(word) + 1):
        clear_screen()
        print(center_vertical(extra_lines=9))
        color = COLORS[(k - 1) % len(COLORS)]
        print(color + render_word(word[:k]) + RESET)
        time.sleep(letter_delay)
    for cycle in range(cycles):
        for j, deco in enumerate(decos):
            clear_screen()
            color = COLORS[j % len(COLORS)]
            print(center_vertical(extra_lines=12))
            print((deco * 5).center(term_size()[0]))
            print()
            print(color + render_word(word) + RESET)
            print()
            print((deco * 5).center(term_size()[0]))
            time.sleep(shimmer_delay)
    clear_screen()
    print(center_vertical(extra_lines=9))
    print("\033[1m\033[92m" + render_word(word) + RESET)
    watermark()
    time.sleep(0.8)

def welcome_console():
    clear_screen()
    os.system("")
    total = 25
    print(center_vertical(extra_lines=3))
    for i in range(total + 1):
        bar = "█" * i + "░" * (total - i)
        pct = i * 100 // total
        print(f"\r  ⏳ ЗАГРУЗКА  [{bar}] {pct}%", end="", flush=True)
        time.sleep(0.07)
    banner_show("WELCOME")
    clear_screen()
    print(center_vertical(extra_lines=10))
    print("\033[1m\033[92m" + render_word("WELCOME") + RESET)
    print()
    for line in ["✨  ДОБРО ПОЖАЛОВАТЬ!  ✨", "Бот готов к работе. Приятного дня!"]:
        print("\033[1m" + line.center(term_size()[0]) + RESET)
        time.sleep(0.4)
    watermark()
    time.sleep(1.4)
    algotovgame_console()

def crash_animation():
    columns, lines = term_size()
    cx, cy = columns // 2, max(4, lines // 2 - 2)

    # 1. Камень летит из левого верхнего угла к центру
    steps = 22
    for i in range(1, steps + 1):
        clear_screen()
        x = int(cx * i / steps)
        y = int(cy * i / steps)
        print("\n" * y)
        print(" " * max(0, x - 6) + "· · ·" + "  " + "🪨")
        time.sleep(0.045)

    # 2. Удар: вспышки белым + тряска
    for flash in range(3):
        clear_screen()
        print("\033[107m" + ("\n" * lines) + "\033[0m", end="")
        time.sleep(0.05)
        clear_screen()
        print("\n" * (cy - 1))
        print((" " * (cx - 2)) + "💥")
        time.sleep(0.08)

    # 3. Трещины расходятся от точки удара
    def cracks_frame(radius):
        grid = [[" "] * columns for _ in range(lines)]
        dirs = [(1, 0), (-1, 0), (0, 1), (0, -1),
                (1, 1), (1, -1), (-1, 1), (-1, -1)]
        glyph = {(1, 0): "─", (-1, 0): "─", (0, 1): "│", (0, -1): "│",
                 (1, 1): "╲", (-1, -1): "╲", (1, -1): "╱", (-1, 1): "╱"}
        for dx, dy in dirs:
            for step in range(1, radius + 1):
                x = cx + dx * step
                y = cy + dy * step // 2
                if 0 <= x < columns and 0 <= y < lines:
                    grid[y][x] = glyph[(dx, dy)]
        grid[cy][cx] = "✳"
        return "\n".join("".join(row) for row in grid)

    max_radius = max(cx, lines)
    for radius in range(2, max_radius, 2):
        clear_screen()
        print(cracks_frame(radius))
        time.sleep(0.07)
    time.sleep(0.6)

def white_fade(step_delay=0.05):
    columns, lines = term_size()
    white_row = "\033[107m" + " " * columns + "\033[0m"
    print("\033[?25l", end="")
    for filled in range(lines + 1):
        clear_screen()
        for _ in range(filled):
            print(white_row)
        time.sleep(step_delay)
    time.sleep(0.7)
    print("\033[?25h", end="")
    clear_screen()

def algotovgame_console():
    banner_show("ALGOTOVGAME", cycles=2)
    clear_screen()
    print(center_vertical(extra_lines=11))
    print("\033[1m\033[94m" + render_word("ALGOTOVGAME") + RESET)
    print()
    for line in ["🎬  ALGOTOVGAME PRESENTS  🎬", "Запускаем систему..."]:
        print("\033[1m" + line.center(term_size()[0]) + RESET)
        time.sleep(0.4)
    watermark()
    time.sleep(1.6)

    # 💥 Камень влетает в стекло
    crash_animation()

    # 🤍 Плавное побеление сверху вниз
    white_fade()

    clear_screen()
    print("\033[1m\033[93m" + "🤖 Подключаемся к Discord...".center(term_size()[0]) + RESET)
    watermark()
    time.sleep(0.8)

# --- ПАРоль И АНИМАЦИИ: только при живой консоли (на хостинге пропускаем) ---
if INTERACTIVE:
    import getpass
    print("====================================")
    entered_password = getpass.getpass("Введите пароль для запуска бота: ")
    if entered_password != BOT_PASSWORD:
        print("\n❌ НЕВЕРНЫЙ ПАРОЛЬ!")
        sys.exit()
    print("✅ Пароль верный.")
    welcome_console()
else:
    # Хостинг: короткая версия без анимаций
    print("✅ ALGOTOVGAME: запуск на хостинге...")
    print("🤖 Подключаемся к Discord...")

# --- DISCORD ---
intents = discord.Intents.default()
intents.presences = True        # видеть статусы (онлайн/AFK/не беспокоить)
intents.voice_states = True
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

afk_timers = {}
bot_loop = None
ping_task_started = False
quiz_task_started = False
quiz_task = None
control_enabled = False

# --- ПРОВЕРКА: АДМИН ИЛИ ВЛАДЕЛЕЦ (fords228) ---
def admin_or_owner():
    async def predicate(ctx):
        if ctx.author.name.lower() == BOT_OWNER.lower():
            return True
        if ctx.author.display_name.lower() == BOT_OWNER.lower():
            return True
        return ctx.author.guild_permissions.administrator
    return commands.check(predicate)

def is_owner(ctx):
    """Только владелец бота (fords228), админам не даём."""
    return (ctx.author.name.lower() == BOT_OWNER.lower()
            or ctx.author.display_name.lower() == BOT_OWNER.lower())

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure):
        await ctx.send("⛔ Эта команда доступна только администраторам.")
        return
    if isinstance(error, commands.CommandNotFound):
        return
    raise error

# --- БАЛЛЫ ---
scores = {}

def load_scores():
    global scores
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            scores = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        scores = {}

def save_scores():
    try:
        with open(SCORES_FILE, "w", encoding="utf-8") as f:
            json.dump(scores, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"[БАЛЛЫ] Не удалось сохранить файл: {e}")

def add_points(user_id, name, pts):
    entry = scores.get(str(user_id), {"name": name, "points": 0})
    entry["points"] += pts
    entry["name"] = name
    scores[str(user_id)] = entry
    save_scores()

def top_scores(n=10):
    return sorted(scores.values(), key=lambda e: e["points"], reverse=True)[:n]

load_scores()

# --- ВИКТОРИНА ---
RIDDLES = [
    ("Зимой и летом одним цветом.", "ёлка"),
    ("Не лает, не кусает, а в дом не пускает.", "замок"),
    ("Сидит дед, во сто шуб одет. Кто его раздевает, тот слёзы проливает.", "лук"),
    ("Что можно увидеть с закрытыми глазами?", "сон"),
    ("Чем больше из неё берёшь, тем больше она становится.", "яма"),
    ("Без окон, без дверей — полна горница людей.", "огурец"),
    ("Два конца, два кольца, а посередине гвоздик.", "ножницы"),
    ("Что становится больше, если перевернуть вверх ногами?", "число 6"),
    ("Висит груша — нельзя скушать.", "лампочка"),
    ("Что всегда идёт, но никогда не приходит?", "сегодня"),
    ("Стоит дом, кто в него войдёт, тот ум приобретёт.", "школа"),
    ("Один льёт, другой пьёт, третий растёт.", "дождь, земля, трава"),
]
POINTS = [50, 30, 10]

def make_example():
    kind = random.choice(["+", "-", "*", "/"])
    if kind == "+":
        a, b = random.randint(10, 200), random.randint(10, 200)
        return f"{a} + {b} = ?", a + b
    if kind == "-":
        a, b = random.randint(50, 300), random.randint(10, 50)
        return f"{a} - {b} = ?", a - b
    if kind == "*":
        a, b = random.randint(2, 15), random.randint(2, 12)
        return f"{a} × {b} = ?", a * b
    b = random.randint(2, 12)
    answer = random.randint(2, 20)
    return f"{b * answer} ÷ {b} = ?", answer

current_item = None
answer_event = None
quiz_aborted = False

async def run_quiz_round():
    global current_item, answer_event, quiz_aborted
    channel = bot.get_channel(QUIZ_CHANNEL_ID)
    if channel is None:
        print("[ВИКТОРИНА] Канал не найден! Проверь QUIZ_CHANNEL_ID.")
        return

    quiz_aborted = False
    count = random.randint(1, 3)
    try:
        await channel.send(
            f"🧠 **ВИКТОРИНА!** Будет {count} задани{'е' if count == 1 else 'я'}: примеры и загадки вперемешку.\n"
            f"Баллы за каждое: 🥇 50 · 🥈 30 · 🥉 10.\n"
            f"Пиши `!ответ <число или слово>`! Остановить раунд: `!стоп`"
        )
    except discord.HTTPException:
        return

    round_earned = {}
    aborted = False

    for num in range(1, count + 1):
        if quiz_aborted:
            aborted = True
            break
        if random.random() < 0.5:
            text, answer = make_example()
            label = "Пример"
        else:
            text, answer = random.choice(RIDDLES)
            label = "Загадка"

        current_item = {"text": text, "answer": answer, "winners": [], "resolved": []}
        answer_event = asyncio.Event()
        try:
            await channel.send(f"📋 **Задание {num}/{count} — {label}:**\n```\n{text}\n```")
        except discord.HTTPException:
            continue
        print(f"[ВИКТОРИНА] Задание {num}/{count}: {text} (ответ: {answer})")

        stopped_during = False
        try:
            await asyncio.wait_for(answer_event.wait(), timeout=ANSWER_TIMEOUT)
        except asyncio.TimeoutError:
            if current_item and len(current_item["winners"]) < 3:
                try:
                    await channel.send(f"⏰ Время вышло! Правильный ответ: **{answer}**")
                except discord.HTTPException:
                    pass
                print(f"[ВИКТОРИНА] Время вышло, ответ: {answer}")
        finally:
            if quiz_aborted:
                stopped_during = True

        if current_item:
            for uid, pts, name in current_item.get("resolved", []):
                round_earned[name] = round_earned.get(name, 0) + pts
        current_item = None
        answer_event = None
        if stopped_during:
            aborted = True
            break

    if round_earned:
        lines = ["🏁 **Раунд завершён! Начислено за раунд:**" if not aborted
                 else "🛑 **Раунд прерван! Начислено за успевшие задания:**"]
        for name, pts in sorted(round_earned.items(), key=lambda x: -x[1]):
            lines.append(f"• **{name}** — +{pts} баллов")
        try:
            await channel.send("\n".join(lines))
        except discord.HTTPException:
            pass
    elif aborted:
        try:
            await channel.send("🛑 **Раунд прерван.** Призовых ответов не было — баллы не начислены.")
        except discord.HTTPException:
            pass

async def quiz_loop():
    await bot.wait_until_ready()
    while not bot.is_closed():
        await asyncio.sleep(QUIZ_INTERVAL_MINUTES * 60)
        if current_item is None:
            await run_quiz_round()

async def stop_quiz_by(actor_name, from_discord=False):
    global quiz_aborted, current_item, answer_event
    if current_item is None and (quiz_task is None or quiz_task.done()):
        return False
    quiz_aborted = True
    if answer_event:
        answer_event.set()
    channel = bot.get_channel(QUIZ_CHANNEL_ID)
    if channel and from_discord:
        try:
            await channel.send(f"🛑 **Викторина остановлена** ({actor_name}). Раунд прекращается!")
        except discord.HTTPException:
            pass
    print(f"[ВИКТОРИНА] Остановлено ({actor_name}).")
    return True

# --- ГЕО ---
geo_cache = None

def get_geo_info():
    global geo_cache
    if geo_cache is not None:
        return geo_cache
    try:
        req = urllib.request.Request(
            "http://ip-api.com/json/?lang=ru",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
        if data.get("status") == "success":
            geo_cache = (data.get("country", "?"), data.get("regionName", "?"), data.get("city", "?"))
        else:
            geo_cache = ("неизвестно", "неизвестно", "неизвестно")
    except Exception as e:
        print(f"[ГЕО] Не удалось определить местоположение: {e}")
        geo_cache = ("неизвестно", "неизвестно", "неизвестно")
    return geo_cache

# --- СЛЕЖКА ---
async def send_spy_log(member, text):
    log_channel = bot.get_channel(LOG_CHANNEL_ID)
    if log_channel:
        try:
            await log_channel.send(f"🕵️ **Слежка:** {member.mention} {text}")
        except discord.HTTPException:
            pass

async def ping_report():
    await bot.wait_until_ready()
    while not bot.is_closed():
        ping = round(bot.latency * 1000)
        if ping < 100:
            color = "🟢"
        elif ping < 250:
            color = "🟡"
        else:
            color = "🔴"
        country, region, city = get_geo_info()
        print(f"\n[AUTO-PING {time.strftime('%H:%M:%S')}] Задержка: {ping} мс. {color}")
        print(f"[ГЕО] Страна: {country} | Область: {region} | Город: {city}")
        await asyncio.sleep(PING_INTERVAL_MINUTES * 60)

# --- ТАЙМЕРЫ AFK ---
async def move_to_afk(member, custom_minutes=None):
    mins = custom_minutes if custom_minutes else TIMEOUT_MINUTES
    print(f"[ТАЙМЕР] Ожидаем {mins} мин для {member.name}...")
    try:
        await asyncio.sleep(mins * 60)
    except asyncio.CancelledError:
        print(f"[ТАЙМЕР] Отменен для {member.name}")
        return
    voice = member.voice
    if voice and voice.channel and (voice.self_deaf or voice.self_mute):
        afk_channel = member.guild.get_channel(AFK_CHANNEL_ID)
        if afk_channel:
            try:
                await member.move_to(afk_channel, reason="AFK: выключен звук")
                print(f"[УСПЕХ] Перемещен {member.name}")
            except discord.HTTPException as e:
                print(f"[ОШИБКА] Не удалось переместить: {e}")
    else:
        print(f"[ТАЙМЕР] {member.name} уже вернул звук — не перемещаем")

def start_timer(member, custom_minutes=None):
    if member.id in afk_timers:
        return
    task = asyncio.run_coroutine_threadsafe(
        move_to_afk(member, custom_minutes), bot_loop
    )
    afk_timers[member.id] = task
    print(f"[ТАЙМЕР] Запущен для {member.name}")

def stop_timer(member):
    task = afk_timers.pop(member.id, None)
    if task:
        task.cancel()
        print(f"[ТАЙМЕР] Отменен для {member.name}")

# --- КОНТРОЛЬ DISCORD (мут всех, кто ниже бота по роли) ---
async def control_mute_member(member):
    try:
        await member.edit(mute=True, reason="Контроль: роль ниже роли бота")
        print(f"[КОНТРОЛЬ] {member.name} замучен (роль ниже роли бота)")
        await send_spy_log(member, "🔇 замучен ботом (Контроль Discord)")
    except discord.Forbidden:
        print(f"[КОНТРОЛЬ] Не хватает прав на мут {member.name}")
    except discord.HTTPException:
        pass

async def control_enforce_all():
    for guild in bot.guilds:
        for member in guild.members:
            if member.bot:
                continue
            voice = member.voice
            if not (voice and voice.channel):
                continue
            if member.top_role.position >= guild.me.top_role.position:
                continue
            if not voice.mute:
                await control_mute_member(member)

async def control_release_all():
    for guild in bot.guilds:
        for member in guild.members:
            if member.bot:
                continue
            voice = member.voice
            if not (voice and voice.channel):
                continue
            if member.top_role.position >= guild.me.top_role.position:
                continue
            if voice.mute:
                try:
                    await member.edit(mute=False, reason="Контроль выключен")
                except (discord.Forbidden, discord.HTTPException):
                    pass
    print("[КОНТРОЛЬ] Выключен — муты сняты")

# ================= КОМАНДЫ =================
# ГИБРИДНЫЕ: работают и как !команда, и как /команда (слеш).
# Все команды, кроме !инфо и !ownerbot, — только для админов или владельца (fords228).
# !всечаты и !всероли — ТОЛЬКО для владельца (fords228).

@bot.hybrid_command(name="инфо", description="Информация об участнике: роль, статус, баллы")
async def инфо(ctx, member: discord.Member = None):
    if member is None:
        member = ctx.author
    entry = scores.get(str(member.id), {"name": member.display_name, "points": 0})
    status_map = {
        discord.Status.online: "🟢 онлайн",
        discord.Status.idle: "🟡 AFK",
        discord.Status.dnd: "🔴 не беспокоить",
        discord.Status.offline: "⚫ офлайн",
    }
    status = status_map.get(member.status, "❓")

    embed = discord.Embed(title=f"👤 Инфо о {member.display_name}", color=discord.Color.blue())
    embed.set_thumbnail(url=member.avatar.url if member.avatar else member.default_avatar.url)
    embed.add_field(name="Роль", value=member.top_role.name, inline=True)
    embed.add_field(name="Статус", value=status, inline=True)
    embed.add_field(name="Баллы", value=str(entry["points"]), inline=True)
    if member.joined_at:
        embed.add_field(name="Дата входа", value=member.joined_at.strftime("%d.%m.%Y %H:%M"), inline=False)
    await ctx.send(embed=embed)

@bot.hybrid_command(name="ownerbot", description="Информация о создателе бота")
async def ownerbot(ctx):
    embed = discord.Embed(
        title="👑 Владелец бота",
        description=(
            "Hi everyone, I'm **Alexander**, the creator of this bot!\n\n"
            "If you're using it, I'd like to express my huge gratitude for using it. "
            "By using the bot, you're helping to increase its popularity. "
            "And it only gets better!\n\n"
            "Thank you all! 💙"
        ),
        color=discord.Color.gold()
    )
    embed.set_thumbnail(url=ctx.guild.me.avatar.url if ctx.guild.me.avatar else ctx.guild.me.default_avatar.url)
    embed.add_field(name="👤 Ник", value="Alexander", inline=True)
    embed.add_field(name="💬 Discord", value=f"`{BOT_OWNER}`", inline=True)
    embed.set_footer(text=f"Запросил: {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
    await ctx.send(embed=embed)

@bot.hybrid_command(name="ответ", description="Ответить на задание викторины: !ответ <число или слово>")
@admin_or_owner()
async def ответ(ctx, *, value: str = None):
    if value is None:
        await ctx.send("Напиши так: `!ответ 42` или `!ответ лампочка` 🙂")
        return
    if current_item is None:
        await ctx.send("Сейчас нет активного задания — жди следующую викторину! 🧠")
        return

    guess = value.strip().lower().rstrip(".!?")
    answer_norm = str(current_item["answer"]).strip().lower()
    is_correct = (guess == answer_norm)
    if not is_correct:
        try:
            is_correct = (float(guess.replace(",", ".")) == float(answer_norm.replace(",", ".")))
        except ValueError:
            pass
    if not is_correct:
        await ctx.send(f"❌ {ctx.author.mention}, не совсем. Попробуй ещё!")
        return

    place = len(current_item["winners"]) + 1
    if place > 3:
        await ctx.send("😌 Все призовые места уже разобраны в этом задании!")
        return

    pts = POINTS[place - 1]
    name = ctx.author.display_name
    current_item["winners"].append(ctx.author.id)
    current_item["resolved"].append((str(ctx.author.id), pts, name))
    add_points(ctx.author.id, name, pts)

    medals = {1: "🥇 1-е место", 2: "🥈 2-е место", 3: "🥉 3-е место"}
    try:
        await ctx.send(f"🎉 **Верно!** {ctx.author.mention} получает **{pts} баллов** ({medals[place]}). Ответ: **{current_item['answer']}**")
    except discord.HTTPException:
        pass
    if place >= 3:
        try:
            await ctx.send("✅ Все три призовых места разобраны — переходим к следующему заданию!")
        except discord.HTTPException:
            pass
        if answer_event:
            answer_event.set()

@bot.hybrid_command(name="стоп", description="Прервать активный раунд викторины")
@admin_or_owner()
async def стоп(ctx):
    stopped = await stop_quiz_by(ctx.author.display_name, from_discord=True)
    if not stopped:
        await ctx.send("Сейчас и так нет активной викторины 🙂")

@bot.hybrid_command(name="баллы", description="Таблица лидеров по баллам викторины")
@admin_or_owner()
async def баллы(ctx):
    if not scores:
        await ctx.send("Пока никто не набрал баллов — участие не принималось 🧮")
        return
    lines = ["🏆 **Таблица лидеров:**"]
    for i, entry in enumerate(top_scores(10), start=1):
        medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"{i}.")
        lines.append(f"{medal} **{entry['name']}** — {entry['points']} баллов")
    await ctx.send("\n".join(lines))

@bot.hybrid_command(name="ban", description="Забанить участника: /ban @user причина")
@admin_or_owner()
async def ban(ctx, member: discord.Member, *, reason: str = "Причина не указана"):
    try:
        await member.ban(reason=reason)
        await ctx.send(f"🚫 {member.mention} забанен. Причина: {reason}")
        await send_spy_log(member, f"🔒 забанен | причина: {reason}")
    except discord.Forbidden:
        await ctx.send("❌ У меня нет прав на бан.")
    except Exception as e:
        await ctx.send(f"❌ Ошибка при бане: {e}")

@bot.hybrid_command(name="kick", description="Кикнуть участника: /kick @user причина")
@admin_or_owner()
async def kick(ctx, member: discord.Member, *, reason: str = "Причина не указана"):
    try:
        await member.kick(reason=reason)
        await ctx.send(f"👋 {member.mention} кикнут. Причина: {reason}")
        await send_spy_log(member, f"👋 кикнут | причина: {reason}")
    except discord.Forbidden:
        await ctx.send("❌ У меня нет прав на кик.")
    except Exception as e:
        await ctx.send(f"❌ Ошибка при кике: {e}")

async def unmute_after(member: discord.Member, role: discord.Role, minutes: int):
    await asyncio.sleep(minutes * 60)
    try:
        await member.remove_roles(role, reason="Авторазмут по истечении времени")
        print(f"[АВТОМУТ] Размучен {member.name} после {minutes} мин.")
    except Exception:
        pass

@bot.hybrid_command(name="mute", description="Замутить участника: /mute @user [минуты] причина (0 = навсегда)")
@admin_or_owner()
async def mute(ctx, member: discord.Member, duration_minutes: int = 0, *, reason: str = "Причина не указана"):
    """duration_minutes = 0 → навсегда"""
    muted_role = None
    for role in ctx.guild.roles:
        if role.name.lower() == "muted":
            muted_role = role
            break

    if not muted_role:
        try:
            muted_role = await ctx.guild.create_role(name="Muted", color=discord.Color.dark_gray())
        except discord.Forbidden:
            await ctx.send("❌ Нет прав на создание роли Muted.")
            return
        except Exception as e:
            await ctx.send(f"❌ Не удалось создать роль Muted: {e}")
            return

    try:
        await member.add_roles(muted_role, reason=reason)
        msg = f"🤫 {member.mention} замучен."
        if duration_minutes > 0:
            msg += f" На {duration_minutes} мин."
            asyncio.create_task(unmute_after(member, muted_role, duration_minutes))
        else:
            msg += " Навсегда."
        msg += f" Причина: {reason}"
        await ctx.send(msg)
        await send_spy_log(member, f"🤫 замучен | длительность: {duration_minutes or 'навсегда'} | причина: {reason}")
    except discord.Forbidden:
        await ctx.send("❌ У меня нет прав выдать роль Muted.")
    except Exception as e:
        await ctx.send(f"❌ Ошибка при муте: {e}")

@bot.hybrid_command(name="unmute", description="Размутить участника: /unmute @user")
@admin_or_owner()
async def unmute(ctx, member: discord.Member):
    muted_role = None
    for role in ctx.guild.roles:
        if role.name.lower() == "muted":
            muted_role = role
            break
    if muted_role and muted_role in member.roles:
        try:
            await member.remove_roles(muted_role, reason="Размут по команде")
            await ctx.send(f"✅ {member.mention} размучен.")
            await send_spy_log(member, "✅ размучен по команде")
        except discord.Forbidden:
            await ctx.send("❌ Нет прав снять роль Muted.")
        except Exception as e:
            await ctx.send(f"❌ Ошибка: {e}")
    else:
        await ctx.send(f"{member.mention} не замучен (или роль Muted не найдена).")

@bot.hybrid_command(name="clear", description="Удалить сообщения в этом канале: /clear количество")
@admin_or_owner()
async def clear(ctx, amount: int = 10):
    if amount < 1 or amount > 100:
        amount = 10
    try:
        deleted = await ctx.channel.purge(limit=amount + 1)  # +1 чтобы убрать и саму команду
        await ctx.send(f"🧹 Удалено {len(deleted) - 1} сообщений.", delete_after=5)
        await send_spy_log(ctx.author, f"🧹 очищено {len(deleted) - 1} сообщений в #{ctx.channel.name}")
    except discord.Forbidden:
        await ctx.send("❌ Нет прав на очистку чата.")
    except Exception as e:
        await ctx.send(f"❌ Ошибка очистки: {e}")

@bot.hybrid_command(name="clearall", description="Очистить ВСЕ текстовые каналы (от 5 до 150 сообщений в каждом)")
@admin_or_owner()
async def clearall(ctx, amount: int = 10):
    """Чистит ВСЕ текстовые каналы сервера: от 5 до 150 сообщений в каждом."""
    if not (5 <= amount <= 150):
        await ctx.send("⚠️ Укажи количество от **5** до **150**.")
        return
    await ctx.defer()
    total_deleted = 0
    failed_channels = []
    for channel in ctx.guild.text_channels:
        remaining = amount
        try:
            while remaining > 0:
                chunk = min(remaining, 100)
                deleted = await channel.purge(limit=chunk)
                total_deleted += len(deleted)
                if len(deleted) < chunk:
                    break
                remaining -= len(deleted)
        except (discord.Forbidden, discord.HTTPException):
            failed_channels.append(channel.name)
    result = f"✅ Готово! Удалено **{total_deleted}** сообщений во всех текстовых каналах."
    if failed_channels:
        result += f"\n⚠️ Не удалось почистить: {', '.join(failed_channels)}"
    await ctx.send(result)
    await send_spy_log(ctx.author, f"🧹 CLEARALL: удалено {total_deleted} сообщений по всем каналам (по {amount})")

@bot.hybrid_command(name="всечаты", description="Написать сообщение во ВСЕ текстовые каналы (только владелец)")
async def всечаты(ctx, *, message: str = None):
    # Доступно ТОЛЬКО владельцу бота (fords228)
    if not is_owner(ctx):
        await ctx.send("⛔ Эта команда доступна только владельцу бота.")
        return
    if not message:
        await ctx.send("Напиши так: `!всечаты Привет, сервер!`")
        return

    # Сообщение отправляется от имени бота, в конце дописывается подпись Owner
    full_text = f"{message}\n-# {OWNER_SIGNATURE}"

    await ctx.defer()
    sent = 0
    failed = []
    for channel in ctx.guild.text_channels:
        try:
            await channel.send(full_text)
            sent += 1
        except (discord.Forbidden, discord.HTTPException):
            failed.append(channel.name)

    result = f"📢 Сообщение отправлено в **{sent}** каналов от имени бота."
    if failed:
        result += f"\n⚠️ Не удалось отправить: {', '.join(failed)}"
    await ctx.send(result)
    await send_spy_log(ctx.author, f"📢 рассылка во все каналы: «{message[:50]}...»")

@bot.hybrid_command(name="всероли", description="Роли участника: /всероли снять @user или /всероли добавить @user [номера]")
async def всероли(ctx, action: str = None, member: discord.Member = None, *, numbers: str = None):
    # Доступно ТОЛЬКО владельцу бота (fords228)
    if not is_owner(ctx):
        await ctx.send("⛔ Эта команда доступна только владельцу бота.")
        return

    if action is None or member is None or action.lower() not in ("снять", "добавить"):
        await ctx.send("Напиши так:\n`!всероли снять @user` — снять все роли\n`!всероли добавить @user` — покажу список ролей с номерами")
        return

    bot_role_position = ctx.guild.me.top_role.position

    if action.lower() == "снять":
        await ctx.defer()
        removable = [r for r in member.roles
                     if r != ctx.guild.default_role
                     and not r.managed
                     and r.position < bot_role_position]
        if not removable:
            await ctx.send(f"ℹ️ У {member.mention} нет ролей, которые я могу снять.")
            return
        try:
            await member.remove_roles(*removable, reason="!всероли снять (владелец)")
        except discord.Forbidden:
            await ctx.send("❌ У меня нет прав на управление ролями.")
            return
        except Exception as e:
            await ctx.send(f"❌ Ошибка при снятии ролей: {e}")
            return
        await ctx.send(f"✅ Снято **{len(removable)}** ролей у {member.mention}.")
        await send_spy_log(member, f"🎭 снято ролей: {len(removable)} (!всероли)")
        return

    # ===== ДОБАВИТЬ: показываем список ролей и ждём номера =====
    addable = [r for r in ctx.guild.roles
               if r != ctx.guild.default_role
               and not r.managed
               and r.position < bot_role_position]
    if not addable:
        await ctx.send("ℹ️ Нет ролей, которые я могу выдать (все — системные или выше меня).")
        return

    # Если номера уже вписали в самой команде: !всероли добавить @user 1 3 7
    if numbers and re.search(r"\d", numbers):
        text = numbers.strip().lower()
        if text in ("все", "всё"):
            picked = addable
        else:
            nums = re.findall(r"\d+", text)
            picked = [addable[int(n) - 1] for n in nums if 1 <= int(n) <= len(addable)]
    else:
        # Показываем список и ждём ответ владельца числами
        lines = [f"🎭 **Роли для выдачи {member.mention}** — напиши **номера через пробел** (можно несколько), или `все`:"]
        for i, r in enumerate(addable, start=1):
            lines.append(f"`{i}.` {r.mention}")
        lines.append(f"⏱ У тебя {ROLE_PICK_TIMEOUT} секунд.")
        await ctx.send("\n".join(lines))

        def check(m):
            return m.author.id == ctx.author.id and m.channel.id == ctx.channel.id

        try:
            reply = await bot.wait_for("message", check=check, timeout=ROLE_PICK_TIMEOUT)
        except asyncio.TimeoutError:
            await ctx.send("⏰ Время вышло — роли не выданы.")
            return

        text = reply.content.strip().lower()
        if text in ("все", "всё"):
            picked = addable
        else:
            nums = re.findall(r"\d+", text)
            picked = [addable[int(n) - 1] for n in nums if 1 <= int(n) <= len(addable)]

    if not picked:
        await ctx.send("🤷 Не распознал номера — роли не выданы.")
        return

    # Убираем дубликаты и те, что уже есть у участника
    picked = list(dict.fromkeys(picked))
    picked = [r for r in picked if r not in member.roles]
    if not picked:
        await ctx.send(f"ℹ️ У {member.mention} уже есть все выбранные роли.")
        return

    await ctx.defer()
    done = 0
    skipped = []
    for i in range(0, len(picked), 10):
        batch = picked[i:i + 10]
        try:
            await member.add_roles(*batch, reason="!всероли добавить (владелец)")
            done += len(batch)
        except discord.Forbidden:
            skipped.extend(r.name for r in batch)
        except Exception:
            skipped.extend(r.name for r in batch)

    result = f"✅ Выдано **{done}** ролей участнику {member.mention}."
    if skipped:
        result += f"\n⚠️ Не удалось выдать: {', '.join(skipped)}"
    await ctx.send(result)
    await send_spy_log(member, f"🎭 выдано ролей: {done} (!всероли)")

# --- СОБЫТИЯ ---
@bot.event
async def on_ready():
    global bot_loop, ping_task_started, quiz_task_started
    bot_loop = asyncio.get_running_loop()
    await bot.change_presence(
        activity=discord.Activity(type=discord.ActivityType.watching, name="за AFK")
    )
    print(f"\n✅ Бот {bot.user} запущен и работает в фоне!")
    print(f"👑 Владелец в коде: {BOT_OWNER} — команды доступны всегда")

    # --- РЕГИСТРАЦИЯ СЛЕШ-КОМАНД (/{команда}) ---
    try:
        if bot.guilds:
            guild = bot.guilds[0]
            await bot.tree.sync(guild=guild)
            print(f"[SLASH] Слеш-команды зарегистрированы на сервере: {guild.name}")
        else:
            await bot.tree.sync()
            print("[SLASH] Слеш-команды зарегистрированы глобально")
    except Exception as e:
        print(f"[SLASH] Ошибка синхронизации: {e}")

    # --- Подтягиваем ВСЕ текстовые каналы с сервера ---
    emoji_map = {"правила": "📜", "информация": "ℹ️", "роли": "🎭",
                 "предупреждения": "⚠️", "развлечения": "🎉",
                 "общение": "💬", "общий": "💬", "флуд": "🗨️", "лог": "📝"}
    new_list = []
    for guild in bot.guilds:
        print("\n--- ВСЕ ТЕКСТОВЫЕ КАНАЛЫ ---")
        for idx, ch in enumerate(guild.text_channels, start=1):
            emoji = "💬"
            for name_l, e in emoji_map.items():
                if name_l in ch.name.lower():
                    emoji = e
                    break
            new_list.append((emoji, ch.name, ch.id))
            print(f"   {idx}. {emoji} {ch.name} — {ch.id}")
        print("--- КОНЕЦ СПИСКА ---\n")
        break  # берём первый сервер
    if new_list:
        CHANNELS.clear()
        CHANNELS.extend(new_list)
        print(f"[СИСТЕМА] Загружено каналов с сервера: {len(new_list)}")

    if not ping_task_started:
        ping_task_started = True
        asyncio.create_task(ping_report())
    if not quiz_task_started:
        quiz_task_started = True
        asyncio.create_task(quiz_loop())

@bot.event
async def on_voice_state_update(member, before, after):
    if member.bot:
        return
    if before.channel != after.channel:
        if after.channel:
            await send_spy_log(member, f"зашел в **{after.channel.name}**")
        else:
            await send_spy_log(member, "вышел из канала")
    if before.self_mute != after.self_mute:
        status = "выключил микрофон 🎤❌" if after.self_mute else "включил микрофон 🎤✅"
        await send_spy_log(member, status)
    if before.self_deaf != after.self_deaf:
        status = "выключил наушники 🎧❌" if after.self_deaf else "включил наушники 🎧✅"
        await send_spy_log(member, status)
    if after.self_deaf or after.self_mute:
        start_timer(member)
    else:
        stop_timer(member)

    # --- КОНТРОЛЬ DISCORD ---
    if control_enabled and member.guild.me.top_role.position > 0:
        below_bot = member.top_role.position < member.guild.me.top_role.position
        if below_bot and after.channel and not after.mute:
            await control_mute_member(member)

# --- КОНСОЛЬНЫЕ ДЕЙСТВИЯ (работают только локально) ---
def send_to_channel_prompt():
    if not bot.is_ready():
        print("\n[ОШИБКА] Бот ещё не подключился, подожди пару секунд.")
        return
    if not CHANNELS:
        print("\n[ОШИБКА] Каналы ещё не загружены — подожди пару секунд.")
        return

    print("\nДоступные каналы:")
    for i, (emoji, name, cid) in enumerate(CHANNELS, start=1):
        print(f"   {i}. {emoji} {name} — {cid}")
    raw = input("Номер канала: ").strip()
    if not raw.isdigit() or not (1 <= int(raw) <= len(CHANNELS)):
        print(f"\n[ОШИБКА] Введи номер от 1 до {len(CHANNELS)}!")
        return
    channel = bot.get_channel(CHANNELS[int(raw) - 1][2])
    if channel is None:
        print("\n[ОШИБКА] Канал не найден (возможно, удалили на сервере).")
        return

    text = input("Сообщение: ").strip()
    if not text:
        print("\n[ОШИБКА] Пустое сообщение!")
        return
    try:
        future = asyncio.run_coroutine_threadsafe(channel.send(text), bot_loop)
        future.result(timeout=10)
        print(f"\n[ОТПРАВЛЕНО] → #{channel.name}: {text}")
    except Exception as e:
        print(f"\n[ОШИБКА] Не удалось отправить: {e}")

def start_quiz_from_console():
    if not bot.is_ready():
        print("\n[ОШИБКА] Бот ещё не подключился, подожди пару секунд.")
        return
    if current_item is not None:
        print("\n[ВИКТОРИНА] Раунд уже идёт — подожди его окончания.")
        return
    asyncio.run_coroutine_threadsafe(run_quiz_round(), bot_loop)
    print("\n[ДЕЙСТВИЕ] Викторина запущена!")

def stop_quiz_from_console():
    if not bot.is_ready():
        print("\n[ОШИБКА] Бот ещё не подключился, подожди пару секунд.")
        return
    future = asyncio.run_coroutine_threadsafe(
        stop_quiz_by("консоль", from_discord=False), bot_loop
    )
    try:
        stopped = future.result(timeout=10)
        if stopped:
            print("\n[ДЕЙСТВИЕ] Викторина прервана! Начисленные баллы сохранены.")
        else:
            print("\n[ИНФО] Сейчас нет активной викторины — останавливать нечего.")
    except Exception as e:
        print(f"\n[ОШИБКА] Не удалось остановить: {e}")

# ================= КОНСОЛЬ: УПРАВЛЕНИЕ РОЛЯМИ (пункт 13) =================
def roles_console():
    if not bot.is_ready():
        print("\n[ОШИБКА] Бот ещё не подключился, подожди пару секунд.")
        return
    if not bot.guilds:
        print("\n[ОШИБКА] Бот не на сервере.")
        return
    guild = bot.guilds[0]

    print("\n--- УПРАВЛЕНИЕ РОЛЯМИ ---")
    name_input = input(f"Имя участника (Enter = {BOT_OWNER}): ").strip().lower()
    found = None
    for member in guild.members:
        if member.bot:
            continue
        if member.name.lower() == name_input or member.display_name.lower() == name_input:
            found = member
            break
    if not found:
        print("\n[ОШИБКА] Пользователь не найден!")
        return

    bot_pos = guild.me.top_role.position
    current = [r for r in found.roles if r != guild.default_role]
    addable = [r for r in guild.roles
               if r != guild.default_role and not r.managed and r.position < bot_pos]

    print(f"\nТекущие роли {found.name}:")
    if current:
        for i, r in enumerate(current, start=1):
            print(f"   {i}. {r.name}")
    else:
        print("   (нет ролей)")

    print("\nРоли сервера, которые я могу выдать:")
    if addable:
        for i, r in enumerate(addable, start=1):
            print(f"   {i}. {r.name}")
    else:
        print("   (нет доступных ролей)")

    print()
    action = input("Действие — [1] снять ВСЕ роли, [2] добавить по номерам, [3] снять по номерам: ").strip()

    if action == '1':
        removable = [r for r in current if r.position < bot_pos and not r.managed]
        if not removable:
            print("\n[ИНФО] Нечего снимать (нет доступных ролей).")
            return
        for r in removable:
            print("   •", r.name)
        confirm = input(f"\nСнять все {len(removable)} ролей у {found.name}? (да/нет): ").strip().lower()
        if confirm not in ("да", "yes", "y", "д"):
            print("\n[ИНФО] Отменено.")
            return
        try:
            future = asyncio.run_coroutine_threadsafe(
                found.remove_roles(*removable, reason="консоль: снять все роли"), bot_loop
            )
            future.result(timeout=60)
            print(f"\n[УСПЕХ] Снято {len(removable)} ролей у {found.name}.")
        except Exception as e:
            print(f"\n[ОШИБКА] Не удалось снять роли: {e}")

    elif action in ('2', '3'):
        source = addable if action == '2' else current
        if not source:
            print("\n[ИНФО] Нет ролей для этого действия.")
            return
        nums_raw = input("Номера ролей через пробел или запятую (можно несколько): ").strip()
        nums = re.findall(r"\d+", nums_raw)
        picked = []
        for n in nums:
            idx = int(n) - 1
            if 0 <= idx < len(source):
                picked.append(source[idx])
        if not picked:
            print("\n[ОШИБКА] Ничего не выбрано (проверь номера).")
            return
        picked = list(dict.fromkeys(picked))
        print("\nВыбрано:")
        for r in picked:
            print("   •", r.name)
        confirm = input(f"\n{'Выдать' if action == '2' else 'Снять'} {len(picked)} ролей у {found.name}? (да/нет): ").strip().lower()
        if confirm not in ("да", "yes", "y", "д"):
            print("\n[ИНФО] Отменено.")
            return
        try:
            if action == '2':
                future = asyncio.run_coroutine_threadsafe(
                    found.add_roles(*picked, reason="консоль: выдача ролей"), bot_loop
                )
            else:
                future = asyncio.run_coroutine_threadsafe(
                    found.remove_roles(*picked, reason="консоль: снятие ролей"), bot_loop
                )
            future.result(timeout=60)
            print(f"\n[УСПЕХ] Обработано ролей: {len(picked)} у {found.name}.")
        except Exception as e:
            print(f"\n[ОШИБКА] Не удалось изменить роли: {e}")

    else:
        print("\n[МЕНЮ] Нет такого действия. Введи 1, 2 или 3.")

# ================= ГЛАВНОЕ МЕНЮ (только при живой консоли) =================
def draw_menu():
    col1, col2 = 7, 40
    width = col1 + col2 + 1

    def sep():
        return "├" + "─" * col1 + "┼" + "─" * col2 + "┤"

    def row(text, color=""):
        if len(text) > col2 - 2:
            text = text[:col2 - 5] + "..."
        return "│ " + color + text.ljust(col2 - 2) + RESET + " │"

    items = [
        ("1",  "Статус таймеров"),
        ("2",  "Очистить все таймеры"),
        ("3",  "Ручной таймер для игрока"),
        ("4",  "Проверить пинг + гео"),
        ("5",  "Скрыть окно в фон"),
        ("6",  "Выход из меню (бот работает)"),
        ("7",  "Написать в канал (по номеру)"),
        ("8",  "Запустить викторину сейчас"),
        ("9",  "Таблица лидеров"),
        ("10", "ПРЕРВАТЬ викторину"),
        ("11", "БЫСТРОЕ ВЫКЛЮЧЕНИЕ бота"),
        ("12", "Контроль Discord (вкл/выкл)"),
        ("13", "Роли: снять/выдать участнику"),
    ]

    print()
    print("┌" + "─" * col1 + "┬" + "─" * col2 + "┐")
    print("│" + GREEN + BOLD + "ГЛАВНОЕ МЕНЮ БОТА".center(width) + RESET + "│")
    print(sep())
    print("│" + CYAN + "Пункт".center(col1) + RESET + "│" + CYAN + "Действие".center(col2) + RESET + "│")
    print(sep())
    for num, text in items:
        color = RED if num == "11" else ""
        print(row(f"[{num.ljust(2)}] {text}", color))
        print(sep())
    # --- интерфейс: ALGOTOVGAME в правом нижнем углу рамки ---
    label = CYAN + BOLD + WATERMARK + RESET
    pad = width - len(WATERMARK) - 1
    print("│" + " " * pad + label + " │")
    print("└" + "─" * col1 + "┴" + "─" * col2 + "┘")


def console_menu():
    global control_enabled
    while True:
        draw_menu()
        try:
            choice = input(f"  {YELLOW}Нажми цифру и Enter (1-13): {RESET}").strip()
        except EOFError:
            break

        if choice == '1':
            print(f"\n[СТАТУС] В таймере: {len(afk_timers)} чел.")
            if afk_timers:
                for m_id, task in afk_timers.items():
                    print(f"   • ID {m_id}: таймер {'идёт' if not task.done() else 'завершён'}")

        elif choice == '2':
            for task in afk_timers.values():
                task.cancel()
            afk_timers.clear()
            print("\n[ДЕЙСТВИЕ] Таймеры очищены!")

        elif choice == '3':
            name_input = input("Имя (как в Discord): ").strip().lower()
            mins_input = input("Минуты (Enter = 10): ").strip()
            found_member = None
            for guild in bot.guilds:
                for member in guild.members:
                    if member.name.lower() == name_input or member.display_name.lower() == name_input:
                        found_member = member
                        break
                if found_member:
                    break
            if not found_member:
                print("\n[ОШИБКА] Пользователь не найден!")
            elif not (found_member.voice and found_member.voice.channel):
                print("\n[ОШИБКА] Пользователь не в голосовом канале!")
            else:
                try:
                    custom_mins = int(mins_input) if mins_input else TIMEOUT_MINUTES
                except ValueError:
                    print("\n[ОШИБКА] Введите число!")
                    custom_mins = None
                if custom_mins:
                    stop_timer(found_member)
                    start_timer(found_member, custom_mins)
                    print(f"\n[ДЕЙСТВИЕ] Запущен таймер на {custom_mins} мин для {found_member.name}")

        elif choice == '4':
            if bot.is_ready():
                ping = round(bot.latency * 1000)
                if ping < 100:
                    color = "🟢"
                elif ping < 250:
                    color = "🟡"
                else:
                    color = "🔴"
                print(f"\n[ПИНГ] Задержка: {ping} мс. {color}")
                country, region, city = get_geo_info()
                print(f"[ГЕО] Страна: {country} | Область: {region} | Город: {city}")
            else:
                print("\n[ПИНГ] Бот сейчас офлайн или подключается...")

        elif choice == '5':
            try:
                import ctypes
                print("\n[ФОН] Окно консоли скрыто. Бот продолжит работать.")
                ctypes.windll.user32.ShowWindow(
                    ctypes.windll.kernel32.GetConsoleWindow(), 0
                )
            except Exception:
                print("\n[ИНФО] На этой системе окно скрыть нельзя (не Windows или хостинг).")

        elif choice == '6':
            print("\n[ИНФО] Меню закрыто. Бот продолжает работать в фоне.")
            print("(Полное выключение — Ctrl+C)")
            return

        elif choice == '7':
            send_to_channel_prompt()

        elif choice == '8':
            start_quiz_from_console()

        elif choice == '9':
            if not scores:
                print("\n[БАЛЛЫ] Пока никто не набрал баллов.")
            else:
                print("\n🏆 ТАБЛИЦА ЛИДЕРОВ:")
                for i, entry in enumerate(top_scores(10), start=1):
                    print(f"   {i}. {entry['name']} — {entry['points']} баллов")

        elif choice == '10':
            stop_quiz_from_console()

        elif choice == '11':
            confirm = input("\nТочно выключить бота? (да/нет): ").strip().lower()
            if confirm in ("да", "yes", "y", "д"):
                print("\n[ВЫКЛЮЧЕНИЕ] Останавливаю бота (пункт меню 11)...")
                try:
                    if bot_loop:
                        asyncio.run_coroutine_threadsafe(bot.close(), bot_loop).result(timeout=10)
                except Exception:
                    pass
                os._exit(0)
            else:
                print("\n[ИНФО] Отменено.")

        elif choice == '12':
            if not bot.is_ready():
                print("\n[ОШИБКА] Бот ещё не подключился.")
            elif not control_enabled:
                control_enabled = True
                asyncio.run_coroutine_threadsafe(control_enforce_all(), bot_loop)
                print("\n🎙 КОНТРОЛЬ ВКЛЮЧЁН: мут всем в войсе ниже роли бота.")
            else:
                control_enabled = False
                asyncio.run_coroutine_threadsafe(control_release_all(), bot_loop)
                print("\n🎙 Контроль выключен: муты сняты.")

        elif choice == '13':
            roles_console()

        else:
            print("\n[МЕНЮ] Нет такой команды. Нажми цифру от 1 до 13.")


# Меню запускаем только если есть живая консоль (на хостинге — пропускаем)
if INTERACTIVE:
    threading.Thread(target=console_menu, daemon=True).start()

try:
    bot.run("")
except KeyboardInterrupt:
    print("\n[ВЫКЛЮЧЕНИЕ] Останавливаю бота (Ctrl+C)...")
    os._exit(0)
except discord.LoginFailure:
    print("\n[ОШИБКА] Неверный токен! Проверь переменную окружения DISCORD_TOKEN.")
    if INTERACTIVE:
        input("Нажми Enter, чтобы закрыть окно...")
    else:
        sys.exit(1)
except discord.PrivilegedIntentsRequired:
    print("\n[ОШИБКА] Не включены привилегированные интенты!")
    print("Зайди в Discord Developer Portal → приложение бота → Bot → включи:")
    print("  • SERVER MEMBERS INTENT")
    print("  • MESSAGE CONTENT INTENT")
    print("  • PRESENCE INTENT")
    sys.exit(1)
