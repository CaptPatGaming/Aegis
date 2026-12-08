import array
import math
import random
import pygame

SCREEN_IS_WIDE = 1000
SCREEN_IS_HIGH = 600
MRWORLDWIDE = 3600
FRAMESPERSECS = 60
GAMELENGTH = 180

BACKGROUNDISCOLORED = (8, 10, 18)
SHIPISCOLOR = (0, 255, 220)
THRUSTINCOLOR = (255, 100, 50)
BOOSTEDCOLOR = (140, 255, 220)
COLORINGPEWPEWS = (255, 240, 90)
COLOREDLANDER = (255, 65, 105)
CHARGEDCOLOR = (255, 65, 105)
BEACONSCOLORATION = (60, 255, 150)
WARNINGLIGHT = (255, 210, 60)
CRATERCOLORING = (70, 80, 95)
TERRAINCOLORING = (40, 200, 120)
GLOWINGTERRAIN = (15, 70, 45)
HUDBACKGROUND = (15, 18, 30)
HUDBORDERCOLOR = (0, 180, 160)


def create_display(fullscreen: bool) -> pygame.Surface:
    if fullscreen:
        return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    return pygame.display.set_mode((SCREEN_IS_WIDE, SCREEN_IS_HIGH))


def present_frame(window: pygame.Surface, canvas: pygame.Surface, fullscreen: bool) -> None:
    if not fullscreen and window.get_size() == (SCREEN_IS_WIDE, SCREEN_IS_HIGH):
        window.blit(canvas, (0, 0))
        return

    win_w, win_h = window.get_size()
    scale = min(win_w / SCREEN_IS_WIDE, win_h / SCREEN_IS_HIGH)
    scaled_w = max(1, int(SCREEN_IS_WIDE * scale))
    scaled_h = max(1, int(SCREEN_IS_HIGH * scale))
    offset_x = (win_w - scaled_w) // 2
    offset_y = (win_h - scaled_h) // 2

    window.fill(BACKGROUNDISCOLORED)
    scaled_surf = pygame.transform.smoothscale(canvas, (scaled_w, scaled_h))
    window.blit(scaled_surf, (offset_x, offset_y))


def delta_wrapper(target_x: float, origin_x: float) -> float:
    dx = (target_x - origin_x) % MRWORLDWIDE
    if dx > MRWORLDWIDE / 2:
        dx -= MRWORLDWIDE
    return dx


class ImNotParticler:
    def __init__(self, x: float, y: float, vx: float, vy: float, colormesurprised: tuple[int, int, int], life_ms: int):
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(vx, vy)
        self.color = colormesurprised
        self.life_ms = life_ms
        self.max_life = life_ms

    def keepmeupdated(self, dt: int) -> bool:
        self.pos.x = (self.pos.x + self.vel.x) % MRWORLDWIDE
        self.pos.y += self.vel.y
        self.vel *= 0.94
        self.life_ms -= dt
        return self.life_ms > 0

    def drawmelikeoneofyourspacewomenJack(self, surface: pygame.Surface, camera_x: float):
        screen_x = SCREEN_IS_WIDE / 2 + delta_wrapper(self.pos.x, camera_x)
        if -20 <= screen_x <= SCREEN_IS_WIDE + 20:
            ratio = max(0.0, self.life_ms / self.max_life)
            col = (
                int(self.color[0] * ratio),
                int(self.color[1] * ratio),
                int(self.color[2] * ratio),
            )
            size = 3 if ratio > 0.5 else 2
            pygame.draw.rect(surface, col, (int(screen_x), int(self.pos.y), size, size))


def Explosivesarefun(
    particles: list[ImNotParticler],
    x: float,
    y: float,
    color: tuple[int, int, int],
    count: int = 22,
    speed_scale: float = 1.0,
):
    for _ in range(count):
        angle = random.uniform(0, math.tau)
        spd = random.uniform(1.5, 6.8) * speed_scale
        particles.append(
            ImNotParticler(
                x,
                y,
                math.cos(angle) * spd,
                math.sin(angle) * spd,
                color,
                random.randint(260, 560),
            )
        )


class putanputanimpactRingonitonit:
    def __init__(self, x: float, y: float, color: tuple[int, int, int], max_radius: float = 42.0):
        self.pos = pygame.math.Vector2(x, y)
        self.color = color
        self.radius = 4.0
        self.max_radius = max_radius
        self.alive = True

    def update(self):
        self.radius += 2.8
        if self.radius >= self.max_radius:
            self.alive = False

    def draw(self, surface: pygame.Surface, camera_x: float):
        screen_x = SCREEN_IS_WIDE / 2 + delta_wrapper(self.pos.x, camera_x)
        if -60 <= screen_x <= SCREEN_IS_WIDE + 60:
            pygame.draw.circle(surface, self.color, (int(screen_x), int(self.pos.y)), int(self.radius), width=2)


class IlovemesomeBeacon:
    def __init__(self, x: float, ground_y: float):
        self.home_x = x % MRWORLDWIDE
        self.ground_y = ground_y
        self.pos = pygame.math.Vector2(self.home_x, ground_y)
        self.state = "GROUNDED"
        self.under_attack = False
        self.fall_speed = 2.6
        self.width = 26
        self.height = 24

    @property
    def alive(self) -> bool:
        return self.state != "DESTROYED"

    def update(self) -> bool:
        if self.state == "FALLING":
            self.pos.y += self.fall_speed
            if self.pos.y >= self.ground_y:
                self.pos.y = self.ground_y
                self.state = "GROUNDED"
                self.under_attack = False
                return True
        return False

    def draw(self, surface: pygame.Surface, camera_x: float, ticks: int):
        screen_x = SCREEN_IS_WIDE / 2 + delta_wrapper(self.pos.x, camera_x)
        if -50 <= screen_x <= SCREEN_IS_WIDE + 50:
            cx, by = int(screen_x), int(self.pos.y)

            if self.state == "DESTROYED":
                pygame.draw.line(surface, CRATERCOLORING, (cx - 12, by), (cx - 4, by - 6), 2)
                pygame.draw.line(surface, CRATERCOLORING, (cx + 4, by - 6), (cx + 12, by), 2)
                return

            blink = (ticks // 110) % 2 == 0
            if self.state == "LIFTED":
                color = WARNINGLIGHT if blink else COLOREDLANDER
            elif self.state == "FALLING":
                color = SHIPISCOLOR if blink else BEACONSCOLORATION
            elif self.under_attack and blink:
                color = WARNINGLIGHT
            else:
                color = BEACONSCOLORATION

            base_pts = [
                (cx - self.width // 2, by),
                (cx + self.width // 2, by),
                (cx + 6, by - self.height),
                (cx - 6, by - self.height),
            ]
            pygame.draw.polygon(surface, color, base_pts, width=2)

            pulse_radius = 4 if (ticks // 250) % 2 == 0 else 5
            pygame.draw.circle(surface, (220, 255, 240), (cx, by - self.height - 8), pulse_radius)


class LikealaserBoltoutoftheBlue:
    def __init__(self, x: float, y: float, facing: int):
        self.pos = pygame.math.Vector2(x, y)
        self.facing = facing
        self.speed = 24.0
        self.length = 36
        self.distance_traveled = 0.0
        self.max_distance = 750.0
        self.alive = True

    def update(self):
        step = self.speed * self.facing
        self.pos.x = (self.pos.x + step) % MRWORLDWIDE
        self.distance_traveled += abs(step)
        if self.distance_traveled >= self.max_distance:
            self.alive = False

    def draw(self, surface: pygame.Surface, camera_x: float):
        screen_x = SCREEN_IS_WIDE / 2 + delta_wrapper(self.pos.x, camera_x)
        if -50 <= screen_x <= SCREEN_IS_WIDE + 50:
            end_x = screen_x - (self.length * self.facing)
            pygame.draw.line(surface, (255, 170, 40), (screen_x, self.pos.y), (end_x, self.pos.y), 4)
            pygame.draw.line(surface, COLORINGPEWPEWS, (screen_x, self.pos.y), (end_x, self.pos.y), 2)


class theHostileshaveLandered:
    def __init__(self, radar_height: int, beacons: list[IlovemesomeBeacon], speed_mult: float, is_charger: bool = False):
        self.radar_height = radar_height
        self.is_charger = is_charger
        self.pos = pygame.math.Vector2(
            random.uniform(0, MRWORLDWIDE),
            radar_height + random.uniform(22, 48),
        )
        self.radius = 14 if is_charger else 16
        self.points_value = 250 if is_charger else 100
        self.alive = True
        self.mode = "MUTANT" if is_charger else "DIVING"
        self.target_beacon: IlovemesomeBeacon | None = None
        self.base_speed = (2.8 if is_charger else 1.75) * speed_mult
        self.lift_speed = 1.25 * speed_mult
        if self.mode == "DIVING":
            self.pick_target(beacons)

    def pick_target(self, beacons: list[IlovemesomeBeacon]):
        available = [b for b in beacons if b.state == "GROUNDED"]
        if not available:
            self.target_beacon = None
            return
        self.target_beacon = min(available, key=lambda b: abs(delta_wrapper(b.pos.x, self.pos.x)))

    def release_beacon(self):
        if self.mode == "LIFTING" and self.target_beacon and self.target_beacon.state == "LIFTED":
            self.target_beacon.state = "FALLING"
            self.target_beacon.under_attack = False
            self.target_beacon = None

    def update(self, beacons: list[IlovemesomeBeacon], player_pos: pygame.math.Vector2) -> IlovemesomeBeacon | None:
        if self.mode == "DIVING":
            if not self.target_beacon or self.target_beacon.state != "GROUNDED":
                self.pick_target(beacons)

            if self.target_beacon:
                dx = delta_wrapper(self.target_beacon.pos.x, self.pos.x)
                dy = (self.target_beacon.pos.y - 26) - self.pos.y

                vx = max(-self.base_speed * 1.15, min(self.base_speed * 1.15, dx * 0.03))
                vy = self.base_speed * (0.95 if abs(dx) < 120 else 0.55)

                self.pos.x = (self.pos.x + vx) % MRWORLDWIDE
                self.pos.y += vy

                if abs(dx) < 110 and dy < 210:
                    self.target_beacon.under_attack = True

                if abs(dx) < 18 and abs(dy) < 16 and self.target_beacon.state == "GROUNDED":
                    self.pos.x = self.target_beacon.pos.x
                    self.target_beacon.state = "LIFTED"
                    self.mode = "LIFTING"
            else:
                self.mode = "MUTANT"
                self.is_charger = True

        elif self.mode == "LIFTING":
            if not self.target_beacon or self.target_beacon.state != "LIFTED":
                self.mode = "DIVING"
                self.pick_target(beacons)
                return None

            self.pos.y -= self.lift_speed
            self.target_beacon.pos.x = self.pos.x
            self.target_beacon.pos.y = self.pos.y + 34

            if self.pos.y <= self.radar_height + 22:
                destroyed = self.target_beacon
                destroyed.state = "DESTROYED"
                self.target_beacon = None
                self.mode = "MUTANT"
                self.is_charger = True
                self.points_value = 300
                self.base_speed *= 1.45
                return destroyed

        elif self.mode == "MUTANT":
            dx = delta_wrapper(player_pos.x, self.pos.x)
            dy = player_pos.y - self.pos.y
            dist = max(1.0, (dx * dx + dy * dy) ** 0.5)
            self.pos.x = (self.pos.x + (dx / dist) * self.base_speed) % MRWORLDWIDE
            self.pos.y += (dy / dist) * (self.base_speed * 0.85)

        return None

    def draw(self, surface: pygame.Surface, camera_x: float):
        screen_x = SCREEN_IS_WIDE / 2 + delta_wrapper(self.pos.x, camera_x)
        if -40 <= screen_x <= SCREEN_IS_WIDE + 40:
            cx, cy = int(screen_x), int(self.pos.y)
            r = self.radius

            if self.mode == "DIVING" and self.target_beacon and self.target_beacon.state == "GROUNDED":
                bx = SCREEN_IS_WIDE / 2 + delta_wrapper(self.target_beacon.pos.x, camera_x)
                by = self.target_beacon.pos.y - 12
                if abs(bx - cx) < 130 and (by - cy) < 220:
                    pygame.draw.line(surface, (110, 40, 60), (cx, cy + r), (int(bx), int(by)), 1)

            if self.mode == "LIFTING" and self.target_beacon:
                pygame.draw.line(surface, WARNINGLIGHT, (cx - 6, cy + r), (cx - 6, cy + 16), 2)
                pygame.draw.line(surface, WARNINGLIGHT, (cx + 6, cy + r), (cx + 6, cy + 16), 2)

            if self.is_charger or self.mode == "MUTANT":
                pts = [(cx, cy + r + 3), (cx + r, cy - r), (cx, cy - r // 2), (cx - r, cy - r)]
                pygame.draw.polygon(surface, CHARGEDCOLOR, pts, width=2)
                pygame.draw.circle(surface, (255, 230, 180), (cx, cy), 3)
            else:
                pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
                pygame.draw.polygon(surface, COLOREDLANDER, pts, width=2)
                pygame.draw.line(surface, COLOREDLANDER, (cx - 8, cy + r - 3), (cx - 13, cy + r + 5), 2)
                pygame.draw.line(surface, COLOREDLANDER, (cx + 8, cy + r - 3), (cx + 13, cy + r + 5), 2)


class Ishipit:
    def __init__(self, x: float, y: float):
        self.pos = pygame.math.Vector2(x, y)
        self.vel = pygame.math.Vector2(0, 0)
        self.facing = 1
        self.base_accel = 0.65
        self.friction = 0.92
        self.base_max_speed = 9.0
        self.boost_max_speed = 17.5
        self.width = 36
        self.height = 16
        self.fire_cooldown = 140
        self.last_shot_time = 0
        self.invuln_until = 0

        self.double_tap_window = 250
        self.boost_duration = 350
        self.boost_cooldown = 600
        self.last_tap_dir = 0
        self.last_tap_time = 0
        self.boost_until = 0
        self.next_boost_allowed = 0
        self.afterimages: list[tuple[float, float, int, int]] = []

    def handle_keydown(self, key: int, now: int) -> bool:
        tap_dir = 0
        if key in (pygame.K_LEFT, pygame.K_a):
            tap_dir = -1
        elif key in (pygame.K_RIGHT, pygame.K_d):
            tap_dir = 1

        if tap_dir != 0:
            if (
                tap_dir == self.last_tap_dir
                and (now - self.last_tap_time) <= self.double_tap_window
                and now >= self.next_boost_allowed
            ):
                self.facing = tap_dir
                self.boost_until = now + self.boost_duration
                self.next_boost_allowed = self.boost_until + self.boost_cooldown
                self.vel.x = tap_dir * self.boost_max_speed
                self.last_tap_dir = 0
                return True
            else:
                self.last_tap_dir = tap_dir
                self.last_tap_time = now
        return False

    def is_boosting(self, now: int) -> bool:
        return now < self.boost_until

    def update(self, keys: pygame.key.ScancodeWrapper, top_bound: int, bottom_bound: int, now: int):
        move_x = (1 if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) else 0) - (
            1 if (keys[pygame.K_LEFT] or keys[pygame.K_a]) else 0
        )
        move_y = (1 if (keys[pygame.K_DOWN] or keys[pygame.K_s]) else 0) - (
            1 if (keys[pygame.K_UP] or keys[pygame.K_w]) else 0
        )

        if move_x != 0:
            self.facing = move_x

        boosting = self.is_boosting(now)
        accel = self.base_accel * (1.85 if boosting else 1.0)
        max_speed = self.boost_max_speed if boosting else self.base_max_speed

        drive_x = self.facing if boosting else move_x
        self.vel.x = (self.vel.x + drive_x * accel) * self.friction
        self.vel.y = (self.vel.y + move_y * self.base_accel) * self.friction

        if self.vel.length() > max_speed:
            self.vel.scale_to_length(max_speed)

        self.pos.x = (self.pos.x + self.vel.x) % MRWORLDWIDE
        self.pos.y = max(top_bound, min(bottom_bound, self.pos.y + self.vel.y))

        if boosting:
            self.afterimages.append((self.pos.x, self.pos.y, self.facing, now + 140))
        self.afterimages = [img for img in self.afterimages if img[3] > now]

    def try_fire(self, current_time: int) -> LikealaserBoltoutoftheBlue | None:
        if current_time - self.last_shot_time >= self.fire_cooldown:
            self.last_shot_time = current_time
            nose_x = (self.pos.x + (self.width / 2) * self.facing) % MRWORLDWIDE
            return LikealaserBoltoutoftheBlue(nose_x, self.pos.y, self.facing)
        return None

    def _get_hull_points(self, screen_x: float, screen_y: float, facing: int):
        nose = (screen_x + (self.width / 2) * facing, screen_y)
        top_wing = (screen_x - (self.width / 2) * facing, screen_y - self.height / 2)
        bottom_wing = (screen_x - (self.width / 2) * facing, screen_y + self.height / 2)
        notch = (screen_x - (self.width / 4) * facing, screen_y)
        return nose, top_wing, notch, bottom_wing

    def draw(self, surface: pygame.Surface, camera_x: float, now: int):
        if now < self.invuln_until and (now // 80) % 2 == 0:
            return

        for ax, ay, afacing, _ in self.afterimages:
            asx = SCREEN_IS_WIDE / 2 + delta_wrapper(ax, camera_x)
            if -50 <= asx <= SCREEN_IS_WIDE + 50:
                pts = self._get_hull_points(asx, ay, afacing)
                pygame.draw.polygon(surface, (0, 110, 120), pts, width=1)

        screen_x = SCREEN_IS_WIDE / 2 + delta_wrapper(self.pos.x, camera_x)
        screen_y = self.pos.y
        nose, top_wing, notch, bottom_wing = self._get_hull_points(screen_x, screen_y, self.facing)

        boosting = self.is_boosting(now)
        if boosting or self.vel.length() > 1.5:
            flame_len = random.uniform(24, 38) if boosting else random.uniform(10, 22)
            flame_col = BOOSTEDCOLOR if boosting else THRUSTINCOLOR
            flame_tip = (screen_x - (self.width / 2 + flame_len) * self.facing, screen_y)
            pygame.draw.polygon(surface, flame_col, [top_wing, notch, bottom_wing, flame_tip])

        pygame.draw.polygon(surface, SHIPISCOLOR, [nose, top_wing, notch, bottom_wing], width=2)


class wowmyAudiosucks:
    def __init__(self):
        self.enabled = False
        try:
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.sample_rate = 22050
            self.sounds = {
                "laser": self._make_sweep(980, 220, 0.09, wave="square", volume=0.18),
                "boost": self._make_sweep(140, 520, 0.22, wave="noise_sweep", volume=0.22),
                "explosion": self._make_noise(0.32, decay=6.5, volume=0.30),
                "alarm": self._make_dual_tone(520, 780, 0.24, volume=0.20),
                "recover": self._make_arpeggio([440, 554, 659, 880], 0.06, volume=0.22),
                "hit": self._make_sweep(260, 65, 0.28, wave="saw", volume=0.32),
                "tick": self._make_sweep(880, 660, 0.05, wave="sine", volume=0.14),
            }
            self.enabled = True
        except pygame.error:
            self.sounds = {}

    def play(self, name: str):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def _make_sweep(self, f_start: float, f_end: float, duration: float, wave: str = "square", volume: float = 0.2):
        n = int(self.sample_rate * duration)
        buf = array.array("h")
        phase = 0.0
        for i in range(n):
            t = i / n
            freq = f_start + (f_end - f_start) * t
            phase += (2.0 * math.pi * freq) / self.sample_rate
            env = (1.0 - t) ** 1.4
            if wave == "square":
                raw = 1.0 if math.sin(phase) >= 0 else -1.0
            elif wave == "saw":
                raw = 2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0
            elif wave == "noise_sweep":
                raw = 0.6 * math.sin(phase) + 0.4 * random.uniform(-1.0, 1.0)
            else:
                raw = math.sin(phase)
            buf.append(int(raw * env * volume * 32767))
        return pygame.mixer.Sound(buffer=buf)

    def _make_noise(self, duration: float, decay: float = 6.0, volume: float = 0.25):
        n = int(self.sample_rate * duration)
        buf = array.array("h")
        last = 0.0
        for i in range(n):
            t = i / n
            env = math.exp(-decay * t)
            white = random.uniform(-1.0, 1.0)
            last = 0.65 * last + 0.35 * white
            buf.append(int(last * env * volume * 32767))
        return pygame.mixer.Sound(buffer=buf)

    def _make_dual_tone(self, f1: float, f2: float, duration: float, volume: float = 0.2):
        n = int(self.sample_rate * duration)
        buf = array.array("h")
        for i in range(n):
            t = i / n
            freq = f1 if (int(t * 6) % 2 == 0) else f2
            env = 1.0 - (t * 0.5)
            raw = 1.0 if math.sin(2.0 * math.pi * freq * (i / self.sample_rate)) >= 0 else -1.0
            buf.append(int(raw * env * volume * 32767))
        return pygame.mixer.Sound(buffer=buf)

    def _make_arpeggio(self, freqs: list[float], step_dur: float, volume: float = 0.2):
        buf = array.array("h")
        for freq in freqs:
            n = int(self.sample_rate * step_dur)
            for i in range(n):
                t = i / n
                env = 1.0 - 0.4 * t
                raw = math.sin(2.0 * math.pi * freq * (i / self.sample_rate))
                buf.append(int(raw * env * volume * 32767))
        return pygame.mixer.Sound(buffer=buf)


class WorldBackdrop:
    def __init__(self, radar_height: int):
        self.radar_height = radar_height
        self.stars = [
            (
                random.uniform(0, MRWORLDWIDE),
                random.uniform(radar_height + 10, SCREEN_IS_HIGH - 120),
                random.choice([0.3, 0.6, 1.0]),
                random.randint(90, 220),
            )
            for _ in range(140)
        ]

        self.segment_width = 75
        num_segments = MRWORLDWIDE // self.segment_width
        self.terrain_points = [
            (i * self.segment_width, SCREEN_IS_HIGH - random.randint(40, 105))
            for i in range(num_segments)
        ]

    def get_terrain_y(self, world_x: float) -> float:
        wx = world_x % MRWORLDWIDE
        idx = int(wx // self.segment_width)
        next_idx = (idx + 1) % len(self.terrain_points)
        x1, y1 = self.terrain_points[idx]
        _, y2 = self.terrain_points[next_idx]
        t = (wx - x1) / self.segment_width
        return y1 + (y2 - y1) * t

    def draw(self, surface: pygame.Surface, camera_x: float):
        for star_x, star_y, parallax, brightness in self.stars:
            effective_cam = (camera_x * parallax) % MRWORLDWIDE
            sx = SCREEN_IS_WIDE / 2 + delta_wrapper(star_x, effective_cam)
            if 0 <= sx <= SCREEN_IS_WIDE:
                color = (brightness, brightness, min(255, brightness + 30))
                size = 2 if parallax == 1.0 else 1
                pygame.draw.rect(surface, color, (sx, star_y, size, size))

        visible_points = []
        for world_x, world_y in self.terrain_points:
            sx = SCREEN_IS_WIDE / 2 + delta_wrapper(world_x, camera_x)
            if -self.segment_width * 2 <= sx <= SCREEN_IS_WIDE + self.segment_width * 2:
                visible_points.append((sx, world_y))

        visible_points.sort(key=lambda p: p[0])

        if len(visible_points) >= 2:
            glow_points = [(x, y + 3) for x, y in visible_points]
            pygame.draw.lines(surface, GLOWINGTERRAIN, False, glow_points, width=6)
            pygame.draw.lines(surface, TERRAINCOLORING, False, visible_points, width=2)


def draw_scanner_hud(
    surface: pygame.Surface,
    player: Ishipit,
    beacons: list[IlovemesomeBeacon],
    enemies: list[theHostileshaveLandered],
    lasers: list[LikealaserBoltoutoftheBlue],
    camera_x: float,
    radar_height: int,
    ticks: int,
    border_color: tuple[int, int, int],
):
    pygame.draw.rect(surface, HUDBACKGROUND, (0, 0, SCREEN_IS_WIDE, radar_height))
    pygame.draw.line(surface, border_color, (0, radar_height), (SCREEN_IS_WIDE, radar_height), 2)

    radar_w = 460
    radar_h = radar_height - 16
    radar_x = (SCREEN_IS_WIDE - radar_w) // 2
    radar_y = 8
    pygame.draw.rect(surface, (10, 14, 24), (radar_x, radar_y, radar_w, radar_h))
    pygame.draw.rect(surface, border_color, (radar_x, radar_y, radar_w, radar_h), 1)

    view_w = (SCREEN_IS_WIDE / MRWORLDWIDE) * radar_w
    cam_radar_x = radar_x + ((camera_x - SCREEN_IS_WIDE / 2) % MRWORLDWIDE) / MRWORLDWIDE * radar_w

    if cam_radar_x + view_w <= radar_x + radar_w:
        pygame.draw.rect(surface, (40, 70, 90), (cam_radar_x, radar_y + 1, view_w, radar_h - 2), 1)
    else:
        right_part = (radar_x + radar_w) - cam_radar_x
        left_part = view_w - right_part
        pygame.draw.rect(surface, (40, 70, 90), (cam_radar_x, radar_y + 1, right_part, radar_h - 2), 1)
        pygame.draw.rect(surface, (40, 70, 90), (radar_x, radar_y + 1, left_part, radar_h - 2), 1)

    def to_radar(wx: float, wy: float) -> tuple[int, int]:
        rx = radar_x + (wx / MRWORLDWIDE) * radar_w
        ry = radar_y + ((wy - radar_height) / (SCREEN_IS_HIGH - radar_height)) * radar_h
        return int(rx), int(ry)

    for b in beacons:
        bx, by = to_radar(b.pos.x, b.pos.y)
        by = min(radar_y + radar_h - 5, max(radar_y + 3, by))
        if b.state == "DESTROYED":
            pygame.draw.rect(surface, CRATERCOLORING, (bx - 1, radar_y + radar_h - 4, 3, 3))
        elif b.state == "LIFTED":
            b_col = WARNINGLIGHT if (ticks // 110) % 2 == 0 else COLOREDLANDER
            pygame.draw.rect(surface, b_col, (bx - 2, by, 5, 5))
        elif b.state == "FALLING":
            pygame.draw.rect(surface, SHIPISCOLOR, (bx - 2, by, 4, 4))
        else:
            b_col = WARNINGLIGHT if (b.under_attack and (ticks // 140) % 2 == 0) else BEACONSCOLORATION
            pygame.draw.rect(surface, b_col, (bx - 2, radar_y + radar_h - 5, 4, 4))

    for laser in lasers:
        lx, ly = to_radar(laser.pos.x, laser.pos.y)
        pygame.draw.rect(surface, COLORINGPEWPEWS, (lx, ly, 2, 1))

    for enemy in enemies:
        ex, ey = to_radar(enemy.pos.x, enemy.pos.y)
        col = CHARGEDCOLOR if enemy.is_charger else COLOREDLANDER
        pygame.draw.circle(surface, col, (ex, ey), 3)

    px, py = to_radar(player.pos.x, player.pos.y)
    pygame.draw.circle(surface, SHIPISCOLOR, (px, py), 3)


def draw_urgency_vignette(surface: pygame.Surface, radar_height: int, pulse_alpha: int):
    if pulse_alpha <= 0:
        return
    edge = pygame.Surface((SCREEN_IS_WIDE, SCREEN_IS_HIGH - radar_height), pygame.SRCALPHA)
    pygame.draw.rect(edge, (255, 45, 70, pulse_alpha), edge.get_rect(), width=10)
    surface.blit(edge, (0, radar_height), special_flags=pygame.BLEND_ADD)


def draw_screen_panel(
    surface: pygame.Surface,
    title_font: pygame.font.Font,
    sub_font: pygame.font.Font,
    small_font: pygame.font.Font,
    heading: str,
    heading_color: tuple[int, int, int],
    lines: list[str],
    prompt: str,
):
    overlay = pygame.Surface((SCREEN_IS_WIDE, SCREEN_IS_HIGH), pygame.SRCALPHA)
    overlay.fill((6, 8, 16, 205))
    surface.blit(overlay, (0, 0))

    panel_w, panel_h = 720, 340
    panel_x = (SCREEN_IS_WIDE - panel_w) // 2
    panel_y = (SCREEN_IS_HIGH - panel_h) // 2 + 15
    pygame.draw.rect(surface, (12, 16, 28), (panel_x, panel_y, panel_w, panel_h))
    pygame.draw.rect(surface, heading_color, (panel_x, panel_y, panel_w, panel_h), width=2)

    title_surf = title_font.render(heading, True, heading_color)
    surface.blit(title_surf, (SCREEN_IS_WIDE // 2 - title_surf.get_width() // 2, panel_y + 28))

    y = panel_y + 96
    for line in lines:
        line_surf = sub_font.render(line, True, (220, 235, 240))
        surface.blit(line_surf, (SCREEN_IS_WIDE // 2 - line_surf.get_width() // 2, y))
        y += 34

    prompt_surf = small_font.render(prompt, True, BEACONSCOLORATION)
    surface.blit(prompt_surf, (SCREEN_IS_WIDE // 2 - prompt_surf.get_width() // 2, panel_y + panel_h - 38))


def main():
    pygame.init()
    audio = wowmyAudiosucks()
    fullscreen = True
    window = create_display(fullscreen)
    canvas = pygame.Surface((SCREEN_IS_WIDE, SCREEN_IS_HIGH))
    pygame.display.set_caption("Aegis Horizon")
    clock = pygame.time.Clock()

    hud_font = pygame.font.SysFont("consolas", 18, bold=True)
    small_font = pygame.font.SysFont("consolas", 14)
    title_font = pygame.font.SysFont("consolas", 44, bold=True)
    sub_font = pygame.font.SysFont("consolas", 19)

    radar_height = 70

    def reset_game():
        backdrop = WorldBackdrop(radar_height)
        player = Ishipit(MRWORLDWIDE / 2, SCREEN_IS_HIGH / 2 - 40)
        beacons = []
        for i in range(6):
            bx = (i * (MRWORLDWIDE / 6)) + 300
            by = backdrop.get_terrain_y(bx)
            beacons.append(IlovemesomeBeacon(bx, by))

        return {
            "backdrop": backdrop,
            "player": player,
            "camera_x": player.pos.x,
            "beacons": beacons,
            "lasers": [],
            "enemies": [],
            "rings": [],
            "particles": [],
            "score": 0,
            "lives": 3,
            "elapsed_ms": 0,
            "last_spawn_ms": 0,
            "last_tick_sec": 31,
            "shake_until": 0,
            "alert_text": "",
            "alert_color": WARNINGLIGHT,
            "alert_until": 0,
            "end_reason": "",
            "bonus_awarded": 0,
        }

    state = "TITLE"
    game = reset_game()

    running = True
    while running:
        dt = clock.tick(FRAMESPERSECS)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    window = create_display(fullscreen)
                elif state in ("TITLE", "VICTORY", "GAME_OVER") and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    game = reset_game()
                    state = "PLAYING"
                elif state == "PLAYING":
                    if event.key == pygame.K_r:
                        game = reset_game()
                    elif event.key == pygame.K_t:
                        game["elapsed_ms"] += 30_000
                    else:
                        if game["player"].handle_keydown(event.key, now):
                            audio.play("boost")

        if state == "PLAYING":
            game["elapsed_ms"] += dt
            remaining_sec = max(0.0, GAMELENGTH - (game["elapsed_ms"] / 1000.0))
            progress = min(1.0, game["elapsed_ms"] / (GAMELENGTH * 1000.0))

            whole_sec = math.ceil(remaining_sec)
            if 1 <= whole_sec <= 30 and whole_sec < game["last_tick_sec"]:
                game["last_tick_sec"] = whole_sec
                audio.play("tick")

            spawn_interval_ms = max(1050, int(2700 - 1650 * progress))
            speed_mult = 1.0 + 0.5 * progress

            if game["elapsed_ms"] - game["last_spawn_ms"] >= spawn_interval_ms:
                game["last_spawn_ms"] = game["elapsed_ms"]
                is_charger = (progress > 0.35) and (random.random() < 0.3)
                game["enemies"].append(
                    theHostileshaveLandered(radar_height, game["beacons"], speed_mult, is_charger=is_charger)
                )

            keys = pygame.key.get_pressed()
            player: Ishipit = game["player"]
            player.update(keys, top_bound=radar_height + 20, bottom_bound=SCREEN_IS_HIGH - 45, now=now)

            if keys[pygame.K_SPACE]:
                bolt = player.try_fire(now)
                if bolt:
                    game["lasers"].append(bolt)
                    audio.play("laser")

            for b in game["beacons"]:
                b.under_attack = False
                if b.update():
                    game["score"] += 300
                    audio.play("recover")
                    game["rings"].append(putanputanimpactRingonitonit(b.pos.x, b.pos.y - 10, BEACONSCOLORATION, max_radius=50))
                    Explosivesarefun(game["particles"], b.pos.x, b.pos.y - 12, BEACONSCOLORATION, count=18, speed_scale=0.8)
                    game["alert_text"] = "BEACON RECOVERED (+300)"
                    game["alert_color"] = BEACONSCOLORATION
                    game["alert_until"] = now + 1600

            for laser in game["lasers"]:
                laser.update()

            for enemy in game["enemies"]:
                prev_mode = enemy.mode
                destroyed_beacon = enemy.update(game["beacons"], player.pos)

                if prev_mode == "DIVING" and enemy.mode == "LIFTING":
                    audio.play("alarm")
                    game["alert_text"] = "WARNING: BEACON ABDUCTED! SHOOT LANDER TO RECOVER!"
                    game["alert_color"] = WARNINGLIGHT
                    game["alert_until"] = now + 2200

                if destroyed_beacon:
                    audio.play("explosion")
                    game["shake_until"] = now + 260
                    game["rings"].append(
                        putanputanimpactRingonitonit(destroyed_beacon.pos.x, destroyed_beacon.pos.y, COLOREDLANDER, max_radius=65)
                    )
                    Explosivesarefun(
                        game["particles"],
                        destroyed_beacon.pos.x,
                        destroyed_beacon.pos.y,
                        WARNINGLIGHT,
                        count=34,
                        speed_scale=1.3,
                    )
                    game["alert_text"] = "BEACON LOST — LANDER MUTATED!"
                    game["alert_color"] = COLOREDLANDER
                    game["alert_until"] = now + 2000

            for laser in game["lasers"]:
                if not laser.alive:
                    continue
                for enemy in game["enemies"]:
                    if not enemy.alive:
                        continue
                    dx = abs(delta_wrapper(laser.pos.x, enemy.pos.x))
                    dy = abs(laser.pos.y - enemy.pos.y)
                    if dx <= enemy.radius + (laser.length * 0.5) and dy <= enemy.radius + 4:
                        laser.alive = False
                        enemy.alive = False
                        audio.play("explosion")
                        if enemy.mode == "LIFTING":
                            enemy.release_beacon()
                            game["score"] += 200
                            game["alert_text"] = "CARRIER DOWN — BEACON DESCENDING!"
                            game["alert_color"] = SHIPISCOLOR
                            game["alert_until"] = now + 1600
                        else:
                            game["score"] += enemy.points_value
                        ring_col = CHARGEDCOLOR if enemy.is_charger else COLOREDLANDER
                        game["rings"].append(putanputanimpactRingonitonit(enemy.pos.x, enemy.pos.y, ring_col, max_radius=38))
                        Explosivesarefun(game["particles"], enemy.pos.x, enemy.pos.y, ring_col, count=24)
                        break

            if now >= player.invuln_until and not player.is_boosting(now):
                for enemy in game["enemies"]:
                    if not enemy.alive:
                        continue
                    dx = abs(delta_wrapper(player.pos.x, enemy.pos.x))
                    dy = abs(player.pos.y - enemy.pos.y)
                    if dx <= enemy.radius + 14 and dy <= enemy.radius + 8:
                        if enemy.mode == "LIFTING":
                            enemy.release_beacon()
                        enemy.alive = False
                        game["lives"] -= 1
                        player.invuln_until = now + 1800
                        game["shake_until"] = now + 240
                        audio.play("hit")
                        game["rings"].append(putanputanimpactRingonitonit(player.pos.x, player.pos.y, SHIPISCOLOR, max_radius=48))
                        Explosivesarefun(game["particles"], player.pos.x, player.pos.y, SHIPISCOLOR, count=26)
                        break

            for ring in game["rings"]:
                ring.update()
            game["particles"] = [p for p in game["particles"] if p.keepmeupdated(dt)]
            game["lasers"] = [l for l in game["lasers"] if l.alive]
            game["enemies"] = [e for e in game["enemies"] if e.alive]
            game["rings"] = [r for r in game["rings"] if r.alive]

            look_ahead = (210 if player.is_boosting(now) else 160) * player.facing
            target_cam = (player.pos.x + look_ahead) % MRWORLDWIDE
            cam_diff = delta_wrapper(target_cam, game["camera_x"])
            game["camera_x"] = (game["camera_x"] + cam_diff * 0.08) % MRWORLDWIDE

            alive_beacons = sum(1 for b in game["beacons"] if b.alive)
            if alive_beacons == 0:
                game["end_reason"] = "All 6 ground energy beacons were lost."
                state = "GAME_OVER"
            elif game["lives"] <= 0:
                game["end_reason"] = "All Aegis interceptors were destroyed."
                state = "GAME_OVER"
            elif remaining_sec <= 0.0:
                bonus = alive_beacons * 500
                game["bonus_awarded"] = bonus
                game["score"] += bonus
                audio.play("recover")
                state = "VICTORY"

        canvas.fill(BACKGROUNDISCOLORED)

        shake_offset = random.uniform(-6, 6) if now < game["shake_until"] else 0.0
        cam_x = (game["camera_x"] + shake_offset) % MRWORLDWIDE

        game["backdrop"].draw(canvas, cam_x)

        for b in game["beacons"]:
            b.draw(canvas, cam_x, now)
        for enemy in game["enemies"]:
            enemy.draw(canvas, cam_x)
        for laser in game["lasers"]:
            laser.draw(canvas, cam_x)
        for particle in game["particles"]:
            particle.drawmelikeoneofyourspacewomenJack(canvas, cam_x)
        for ring in game["rings"]:
            ring.draw(canvas, cam_x)
        game["player"].draw(canvas, cam_x, now)

        remaining_sec = max(0.0, GAMELENGTH - (game["elapsed_ms"] / 1000.0))
        in_final_30 = (state == "PLAYING") and (0 < remaining_sec <= 30.0)
        pulse_wave = (math.sin(now * 0.012) + 1.0) * 0.5 if in_final_30 else 0.0
        hud_border = (
            int(HUDBORDERCOLOR[0] + (255 - HUDBORDERCOLOR[0]) * pulse_wave),
            int(HUDBORDERCOLOR[1] * (1.0 - 0.7 * pulse_wave)),
            int(HUDBORDERCOLOR[2] * (1.0 - 0.6 * pulse_wave)),
        )
        if in_final_30:
            draw_urgency_vignette(canvas, radar_height, int(65 * pulse_wave))

        draw_scanner_hud(
            canvas,
            game["player"],
            game["beacons"],
            game["enemies"],
            game["lasers"],
            cam_x,
            radar_height,
            now,
            hud_border,
        )
        mins = int(remaining_sec) // 60
        secs = int(remaining_sec) % 60
        alive_beacons = sum(1 for b in game["beacons"] if b.alive)

        player = game["player"]
        boost_ready = now >= player.next_boost_allowed
        boost_text = "BOOST: ACTIVE" if player.is_boosting(now) else ("BOOST: READY (2x A/D)" if boost_ready else "BOOST: CHARGING")
        boost_col = BOOSTEDCOLOR if player.is_boosting(now) else (SHIPISCOLOR if boost_ready else (110, 130, 140))

        score_surf = hud_font.render(f"SCORE: {game['score']:05d}", True, (220, 240, 245))
        ships_surf = small_font.render(f"SHIPS: {'▲ ' * max(0, game['lives'])}", True, SHIPISCOLOR)
        boost_surf = small_font.render(boost_text, True, boost_col)
        canvas.blit(score_surf, (16, 10))
        canvas.blit(ships_surf, (16, 32))
        canvas.blit(boost_surf, (16, 48))

        timer_color = (255, 80, 90) if in_final_30 else (240, 245, 255)
        timer_surf = hud_font.render(f"TIME: {mins:02d}:{secs:02d}", True, timer_color)
        beacon_surf = small_font.render(f"BEACONS: {alive_beacons}/6", True, BEACONSCOLORATION)
        canvas.blit(timer_surf, (SCREEN_IS_WIDE - timer_surf.get_width() - 16, 14))
        canvas.blit(beacon_surf, (SCREEN_IS_WIDE - beacon_surf.get_width() - 16, 40))

        if state == "PLAYING" and now < game["alert_until"]:
            alert_surf = small_font.render(game["alert_text"], True, game["alert_color"])
            canvas.blit(alert_surf, (SCREEN_IS_WIDE // 2 - alert_surf.get_width() // 2, radar_height + 10))

        if state == "TITLE":
            draw_screen_panel(
                canvas,
                title_font,
                sub_font,
                small_font,
                "AEGIS HORIZON",
                SHIPISCOLOR,
                [
                    "Defend 6 ground energy beacons across a 3-minute sprint.",
                    "Shoot Landers lifting beacons to drop them safely (+300).",
                    "Move: WASD / Arrows  |  Boost: 2x A/D or Left/Right  |  Fire: SPACE",
                ],
                "Press ENTER or SPACE to Launch  (F11: Toggle Fullscreen)",
            )
        elif state == "VICTORY":
            draw_screen_panel(
                canvas,
                title_font,
                sub_font,
                small_font,
                "HORIZON SECURED",
                BEACONSCOLORATION,
                [
                    f"Surviving Beacons: {alive_beacons}/6  (+{game['bonus_awarded']} Bonus)",
                    f"Final Score: {game['score']:05d}",
                    "All 180 seconds survived.",
                ],
                "Press ENTER or SPACE to Play Again",
            )
        elif state == "GAME_OVER":
            survived_sec = min(GAMELENGTH, int(game["elapsed_ms"] // 1000))
            draw_screen_panel(
                canvas,
                title_font,
                sub_font,
                small_font,
                "DEFENSE FAILED",
                COLOREDLANDER,
                [
                    game["end_reason"],
                    f"Time Survived: {survived_sec}s  |  Final Score: {game['score']:05d}",
                ],
                "Press ENTER or SPACE to Retry",
            )

        present_frame(window, canvas, fullscreen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()