"""
Battle Squares: Охота за Оружием
Готовый рабочий пример на Python + Pygame + SQLite

Запуск:
1) Установите pygame: pip install pygame
2) Запустите: python main.py

Функционал:
- Создаёт game.db с таблицами heroes, weapons, battles и заполняет начальными данными
- Игрок (синий квадрат) ходит стрелками
- На карте появляются враги (красный/зелёный/жёлтый) и предметы-оружие (меч, топор, щит)
- Подбор оружия даёт временные бонусы
- Столкновение с врагом инициирует бой; результат записывается в battles
- Победитель восстанавливает здоровье и получает случайный бонус

Файл — single-file пример, легко расширять.
"""

import pygame
import sqlite3
import random
import os
from datetime import datetime, timedelta

# -------------------------
# Настройки
# -------------------------
DB_PATH = "game.db"
SCREEN_W, SCREEN_H = 800, 600
FPS = 60
PLAYER_SPEED = 4
ENEMY_SPEED = 2
ITEM_LIFETIME = 20  # seconds before item despawns
WEAPON_DURATION = 20  # seconds effect lasts after pickup

# -------------------------
# Database helper
# -------------------------
class Database:
    def __init__(self, path=DB_PATH):
        self.path = path
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
        self._ensure_initial_data()

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS heroes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                health INTEGER,
                armor INTEGER,
                weapon_id INTEGER,
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0
            )
        ''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS weapons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                attack_power INTEGER,
                armor_bonus INTEGER,
                health_bonus INTEGER
            )
        ''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS battles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                player_name TEXT,
                enemy_name TEXT,
                result TEXT,
                date TEXT
            )
        ''')
        self.conn.commit()

    def _ensure_initial_data(self):
        cur = self.conn.cursor()
        # Weapons
        cur.execute("SELECT COUNT(*) FROM weapons")
        if cur.fetchone()[0] == 0:
            weapons = [
                ("Меч", 8, 0, 0),
                ("Топор", 12, 0, -5),
                ("Щит", 3, 5, 10)
            ]
            cur.executemany("INSERT INTO weapons (name, attack_power, armor_bonus, health_bonus) VALUES (?, ?, ?, ?)", weapons)

        # Heroes: player + three enemies
        cur.execute("SELECT COUNT(*) FROM heroes")
        if cur.fetchone()[0] == 0:
            heroes = [
                ("player", 100, 2, None, 0, 0),
                ("enemy_red", 60, 1, None, 0, 0),
                ("enemy_green", 80, 3, None, 0, 0),
                ("enemy_yellow", 50, 0, None, 0, 0)
            ]
            cur.executemany("INSERT INTO heroes (name, health, armor, weapon_id, wins, losses) VALUES (?, ?, ?, ?, ?, ?)", heroes)

        self.conn.commit()

    def get_weapon(self, weapon_id):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM weapons WHERE id = ?", (weapon_id,))
        return cur.fetchone()

    def list_weapons(self):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM weapons")
        return cur.fetchall()

    def get_hero(self, name):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM heroes WHERE name = ?", (name,))
        return cur.fetchone()

    def update_hero_stats(self, name, health=None, wins=None, losses=None, armor=None, weapon_id=None):
        cur = self.conn.cursor()
        updates = []
        params = []
        if health is not None:
            updates.append("health = ?")
            params.append(int(health))
        if wins is not None:
            updates.append("wins = ?")
            params.append(int(wins))
        if losses is not None:
            updates.append("losses = ?")
            params.append(int(losses))
        if armor is not None:
            updates.append("armor = ?")
            params.append(int(armor))
        if weapon_id is not None:
            updates.append("weapon_id = ?")
            params.append(weapon_id)
        if not updates:
            return
        params.append(name)
        sql = f"UPDATE heroes SET {', '.join(updates)} WHERE name = ?"
        cur.execute(sql, tuple(params))
        self.conn.commit()

    def log_battle(self, player_name, enemy_name, result):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO battles (player_name, enemy_name, result, date) VALUES (?, ?, ?, ?)",
                    (player_name, enemy_name, result, datetime.utcnow().isoformat()))
        self.conn.commit()

    def close(self):
        self.conn.close()

# -------------------------
# Game entities
# -------------------------
class Weapon:
    def __init__(self, wid, name, attack_power, armor_bonus, health_bonus):
        self.id = wid
        self.name = name
        self.attack_power = attack_power
        self.armor_bonus = armor_bonus
        self.health_bonus = health_bonus

    def __repr__(self):
        return f"Weapon({self.name}, atk={self.attack_power}, arm={self.armor_bonus}, hp={self.health_bonus})"

class Hero:
    SIZE = 32

    def __init__(self, name, x, y, color, base_health, base_armor, db: Database, is_player=False):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.base_health = base_health
        self.health = base_health
        self.base_armor = base_armor
        self.armor = base_armor
        self.weapon = None
        self.weapon_expires_at = None
        self.db = db
        self.is_player = is_player
        self.wins = 0
        self.losses = 0

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.SIZE, self.SIZE)

    @property
    def attack(self):
        atk = 5  # base attack
        if self.weapon:
            atk += self.weapon.attack_power
        return atk

    def apply_weapon(self, weapon: Weapon):
        self.weapon = weapon
        self.weapon_expires_at = datetime.utcnow() + timedelta(seconds=WEAPON_DURATION)
        # apply health/armor bonuses immediately
        self.armor = self.base_armor + (weapon.armor_bonus or 0)
        self.health = min(self.base_health + (weapon.health_bonus or 0), self.base_health + 200)

    def clear_weapon_if_expired(self):
        if self.weapon and datetime.utcnow() >= self.weapon_expires_at:
            self.weapon = None
            self.weapon_expires_at = None
            self.armor = self.base_armor

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect)
        # small health bar
        hp_w = self.SIZE
        hp_h = 5
        hp_pct = max(0, self.health) / max(1, self.base_health)
        pygame.draw.rect(surface, (100, 100, 100), (self.x, self.y - 8, hp_w, hp_h))
        pygame.draw.rect(surface, (0, 200, 0), (self.x, self.y - 8, hp_w * hp_pct, hp_h))

    def revive(self, x, y):
        self.x = x
        self.y = y
        self.health = self.base_health
        self.armor = self.base_armor
        self.weapon = None
        self.weapon_expires_at = None

class Item:
    SIZE = 20

    def __init__(self, weapon: Weapon, x, y):
        self.weapon = weapon
        self.x = x
        self.y = y
        self.spawned_at = datetime.utcnow()

    @property
    def rect(self):
        return pygame.Rect(self.x, self.y, self.SIZE, self.SIZE)

    def draw(self, surface):
        # use different small icons per weapon name
        if 'Меч' in self.weapon.name:
            color = (200, 50, 50)
        elif 'Топор' in self.weapon.name:
            color = (150, 75, 0)
        elif 'Щит' in self.weapon.name:
            color = (50, 50, 200)
        else:
            color = (255, 255, 255)
        pygame.draw.rect(surface, color, self.rect)

    def is_expired(self):
        return (datetime.utcnow() - self.spawned_at).total_seconds() > ITEM_LIFETIME

# -------------------------
# Battle logic
# -------------------------
class BattleManager:
    def __init__(self, db: Database):
        self.db = db

    def fight(self, player: Hero, enemy: Hero):
        # both lose health depending on attack and armor
        # simple formula: damage = max(1, attack - armor)
        player.clear_weapon_if_expired()
        enemy.clear_weapon_if_expired()

        player_attack = player.attack
        enemy_attack = enemy.attack
        dmg_to_enemy = max(1, player_attack - enemy.armor)
        dmg_to_player = max(1, enemy_attack - player.armor)

        # apply damage simultaneously
        enemy.health -= dmg_to_enemy
        player.health -= dmg_to_player

        # determine result
        result = None
        if enemy.health <= 0 and player.health > 0:
            result = 'win'
        elif player.health <= 0 and enemy.health > 0:
            result = 'lose'
        elif enemy.health <= 0 and player.health <= 0:
            # tie -> both lose, treat as player loss for simplicity
            result = 'lose'

        # update DB and stats
        if result == 'win':
            player.wins += 1
            enemy.losses += 1
            # winner recovers some health and random stat buff
            player.health = min(player.base_health + 30, player.base_health + 100)
            # small random permanent buff: +0..2 base armor or +0..5 base health
            if random.random() < 0.5:
                player.base_armor += random.randint(0, 2)
            else:
                player.base_health += random.randint(0, 5)

            # revive enemy at random place
            ex, ey = random.randint(0, SCREEN_W - enemy.SIZE), random.randint(0, SCREEN_H - enemy.SIZE)
            enemy.revive(ex, ey)

            # record in DB
            self.db.update_hero_stats(player.name, health=player.health, wins=player.wins, armor=player.base_armor)
            self.db.update_hero_stats(enemy.name, health=enemy.health, losses=enemy.losses)
            self.db.log_battle(player.name, enemy.name, 'win')

            return 'win'

        elif result == 'lose':
            player.losses += 1
            enemy.wins += 1
            # revive player
            px, py = random.randint(0, SCREEN_W - player.SIZE), random.randint(0, SCREEN_H - player.SIZE)
            player.revive(px, py)
            # enemy recovers a bit
            enemy.health = min(enemy.base_health + 20, enemy.base_health + 100)

            self.db.update_hero_stats(player.name, health=player.health, losses=player.losses)
            self.db.update_hero_stats(enemy.name, health=enemy.health, wins=enemy.wins)
            self.db.log_battle(player.name, enemy.name, 'lose')

            return 'lose'

        else:
            # ongoing; update health in DB
            self.db.update_hero_stats(player.name, health=player.health)
            self.db.update_hero_stats(enemy.name, health=enemy.health)
            return 'ongoing'

# -------------------------
# Game manager
# -------------------------
class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
        pygame.display.set_caption('Battle Squares: Охота за Оружием')
        self.clock = pygame.time.Clock()
        self.db = Database()
        self.battle_manager = BattleManager(self.db)
        self.weapons = [Weapon(w['id'], w['name'], w['attack_power'], w['armor_bonus'], w['health_bonus']) for w in self.db.list_weapons()]

        # load heroes from DB
        self.player = self._create_hero_from_db('player', True)
        self.enemies = [self._create_hero_from_db('enemy_red', False),
                        self._create_hero_from_db('enemy_green', False),
                        self._create_hero_from_db('enemy_yellow', False)]

        # position them
        self.player.x, self.player.y = SCREEN_W // 2, SCREEN_H // 2
        for e in self.enemies:
            e.x, e.y = random.randint(0, SCREEN_W - e.SIZE), random.randint(0, SCREEN_H - e.SIZE)

        self.items = []
        self.spawn_item_timer = 0
        self.font = pygame.font.SysFont(None, 20)

    def _create_hero_from_db(self, name, is_player=False):
        row = self.db.get_hero(name)
        if not row:
            raise RuntimeError(f"Hero {name} not in DB")
        color = (0, 0, 255) if is_player else ((200, 0, 0) if 'red' in name else (0, 200, 0) if 'green' in name else (200, 200, 0))
        h = Hero(name, 0, 0, color, row['health'], row['armor'], self.db, is_player=is_player)
        h.wins = row['wins']
        h.losses = row['losses']
        return h

    def spawn_item(self):
        weapon = random.choice(self.weapons)
        x = random.randint(0, SCREEN_W - Item.SIZE)
        y = random.randint(0, SCREEN_H - Item.SIZE)
        self.items.append(Item(weapon, x, y))

    def update(self, dt):
        # remove expired items
        self.items = [it for it in self.items if not it.is_expired()]
        # spawn occasionally
        self.spawn_item_timer += dt
        if self.spawn_item_timer > 2.0:  # every ~2 seconds try spawn
            if len(self.items) < 5 and random.random() < 0.6:
                self.spawn_item()
            self.spawn_item_timer = 0

        # check collisions: player & items
        for it in self.items[:]:
            if self.player.rect.colliderect(it.rect):
                # pick up
                self.player.apply_weapon(it.weapon)
                # update DB player's weapon_id
                self.db.update_hero_stats(self.player.name, weapon_id=it.weapon.id, health=self.player.health, armor=self.player.base_armor)
                self.items.remove(it)

        # check collisions: player & enemies
        for e in self.enemies:
            if self.player.rect.colliderect(e.rect):
                res = self.battle_manager.fight(self.player, e)
                # show message briefly (handled in draw)

        # simple AI: enemies move toward player
        for e in self.enemies:
            dx = self.player.x - e.x
            dy = self.player.y - e.y
            dist = max(1, (dx ** 2 + dy ** 2) ** 0.5)
            e.x += int(ENEMY_SPEED * dx / dist)
            e.y += int(ENEMY_SPEED * dy / dist)
            # clamp inside screen
            e.x = max(0, min(e.x, SCREEN_W - e.SIZE))
            e.y = max(0, min(e.y, SCREEN_H - e.SIZE))

        # clear expired weapons
        self.player.clear_weapon_if_expired()
        for e in self.enemies:
            e.clear_weapon_if_expired()

        # despawn items expired already filtered

    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.player.x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.player.x += PLAYER_SPEED
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.player.y -= PLAYER_SPEED
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.player.y += PLAYER_SPEED

        # clamp
        self.player.x = max(0, min(self.player.x, SCREEN_W - self.player.SIZE))
        self.player.y = max(0, min(self.player.y, SCREEN_H - self.player.SIZE))

    def draw_hud(self):
        # player stats
        lines = [f"HP: {int(self.player.health)} / {int(self.player.base_health)}",
                 f"Armor: {int(self.player.armor)}",
                 f"Attack: {int(self.player.attack)}",
                 f"Wins: {self.player.wins}  Losses: {self.player.losses}"]
        if self.player.weapon:
            remaining = int((self.player.weapon_expires_at - datetime.utcnow()).total_seconds())
            lines.append(f"Weapon: {self.player.weapon.name} ({remaining}s)")
        else:
            lines.append("Weapon: None")

        for i, line in enumerate(lines):
            surf = self.font.render(line, True, (255, 255, 255))
            self.screen.blit(surf, (6, 6 + i * 18))

    def draw(self):
        self.screen.fill((30, 30, 30))
        # items
        for it in self.items:
            it.draw(self.screen)
        # enemies
        for e in self.enemies:
            e.draw(self.screen)
        # player
        self.player.draw(self.screen)
        # hud
        self.draw_hud()
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False

            self.handle_input()
            self.update(dt)
            self.draw()

        self.db.close()
        pygame.quit()


if __name__ == '__main__':
    game = Game()
    game.run()
