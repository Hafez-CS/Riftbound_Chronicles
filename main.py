import math
import random
import sys
import pygame

# RIFTBOUND: CHRONICLES OF THE FRACTURED SKY
# Procedural-art Pygame game. No external assets required.
pygame.init()
try:
    pygame.mixer.init()
    AUDIO_OK = True
except pygame.error:
    AUDIO_OK = False

W, H = 1280, 800
FPS = 60
SCREEN = pygame.display.set_mode((W, H))
pygame.display.set_caption("RIFTBOUND: Chronicles of the Fractured Sky")
CLOCK = pygame.time.Clock()

FONT_CACHE = {}
def font(size, bold=False):
    key = (size, bold)
    if key not in FONT_CACHE:
        FONT_CACHE[key] = pygame.font.SysFont("consolas", size, bold=bold)
    return FONT_CACHE[key]

WHITE = (235, 246, 255)
MUTED = (145, 171, 196)
DARK = (5, 8, 20)
CYAN = (62, 242, 255)
MAGENTA = (255, 61, 196)
GOLD = (255, 210, 90)
RED = (255, 75, 105)
GREEN = (95, 255, 165)

GALAXIES = [
    {"name":"MILKY WAY", "subtitle":"THE CRADLE OF ASH", "color":(60,220,255), "accent":(120,85,255), "desc":"Earth's last signal is still alive.", "boss":"THE WARDEN", "kind":"nebula"},
    {"name":"ANDROMEDA", "subtitle":"THE GLASS TIDE", "color":(255,105,220), "accent":(100,125,255), "desc":"A mirror ocean remembers every death.", "boss":"MIRROR EMPRESS", "kind":"crystal"},
    {"name":"TRIANGULUM", "subtitle":"THE HOLLOW ENGINE", "color":(255,190,75), "accent":(255,70,85), "desc":"A dead star has learned to breathe.", "boss":"THE STAR-EATER", "kind":"ember"},
    {"name":"SOMBRERO", "subtitle":"THE VEIL OF THIEVES", "color":(180,130,255), "accent":(70,245,210), "desc":"Something steals the light between frames.", "boss":"VEIL STALKER", "kind":"void"},
    {"name":"WHIRLPOOL", "subtitle":"THE SPIRAL WAR", "color":(100,255,165), "accent":(60,145,255), "desc":"Two civilizations fight over one orbit.", "boss":"THE CONFLUENCE", "kind":"spiral"},
    {"name":"PINWHEEL", "subtitle":"THE GARDEN OF MACHINES", "color":(255,130,95), "accent":(255,225,100), "desc":"Metal forests grow faster than memory.", "boss":"ROOT PROTOCOL", "kind":"bio"},
    {"name":"CYBER CITY", "subtitle":"NEON AFTERLIGHT", "color":(65,255,230), "accent":(255,65,170), "desc":"The city is a planet-sized machine.", "boss":"THE CITY-MIND", "kind":"city"},
]

def clamp(v, lo, hi):
    return max(lo, min(hi, v))

def lerp_color(a, b, t):
    return tuple(int(a[i] + (b[i]-a[i])*t) for i in range(3))

def glow_circle(surf, color, pos, radius, alpha=100):
    x, y = int(pos[0]), int(pos[1])
    for r, a in ((radius*2.8, alpha//7), (radius*1.9, alpha//4), (radius*1.35, alpha//2)):
        if r > 0:
            layer = pygame.Surface((int(r*2+4), int(r*2+4)), pygame.SRCALPHA)
            pygame.draw.circle(layer, (*color, a), (layer.get_width()//2, layer.get_height()//2), int(r))
            surf.blit(layer, (x-layer.get_width()//2, y-layer.get_height()//2), special_flags=pygame.BLEND_ADD)
    pygame.draw.circle(surf, color, (x,y), max(1,int(radius)))

def draw_text(surf, text, x, y, size, color=WHITE, bold=False, center=False):
    obj = font(size, bold).render(str(text), True, color)
    rect = obj.get_rect()
    if center: rect.center = (int(x), int(y))
    else: rect.topleft = (int(x), int(y))
    surf.blit(obj, rect)
    return rect

def panel(surf, rect, fill=(8,14,32,220), border=(65,180,220), width=1):
    x,y,w,h = rect
    layer = pygame.Surface((w,h), pygame.SRCALPHA)
    pygame.draw.rect(layer, fill, (0,0,w,h), border_radius=12)
    pygame.draw.rect(layer, (*border,190), (0,0,w,h), width, border_radius=12)
    # tiny sci-fi corner cuts
    for px,py,dx,dy in ((12,12,1,1),(w-12,12,-1,1),(12,h-12,1,-1),(w-12,h-12,-1,-1)):
        pygame.draw.line(layer, (*border,255), (px,py), (px+dx*12,py), 2)
        pygame.draw.line(layer, (*border,255), (px,py), (px,py+dy*12), 2)
    surf.blit(layer,(x,y))

class Star:
    def __init__(self):
        self.x = random.randrange(W); self.y = random.randrange(H)
        self.z = random.uniform(.25, 1.0)
        self.r = 1 if self.z < .7 else 2
        self.phase = random.random()*6.28
    def update(self, dt, speed=1):
        self.y += (12 + self.z*38) * dt * speed
        self.phase += dt*2
        if self.y > H+3: self.y = -3; self.x = random.randrange(W)
    def draw(self, surf, tint=(190,220,255)):
        pulse = .55 + .45*math.sin(self.phase)
        c = tuple(int(v*pulse*self.z) for v in tint)
        pygame.draw.circle(surf,c,(int(self.x),int(self.y)),self.r)

class Particle:
    def __init__(self, x,y,color, speed=None, life=None, radius=None):
        a = random.random()*math.tau
        s = speed if speed is not None else random.uniform(45,300)
        self.x,self.y=x,y
        self.vx,self.vy=math.cos(a)*s,math.sin(a)*s
        self.life = life if life is not None else random.uniform(.22,.75)
        self.maxlife=self.life
        self.r=radius if radius is not None else random.uniform(2,5)
        self.color=color
    def update(self,dt):
        self.x += self.vx*dt; self.y += self.vy*dt
        self.vx *= .985; self.vy *= .985
        self.life -= dt
    def draw(self,surf):
        if self.life <= 0: return
        t=clamp(self.life/self.maxlife,0,1)
        pygame.draw.circle(surf, self.color, (int(self.x),int(self.y)), max(1,int(self.r*t)))

def burst(particles,x,y,color,count=18):
    for _ in range(count):
        particles.append(Particle(x,y,color))

class Bullet:
    def __init__(self,x,y,vx,vy,color,damage=1, friendly=True, radius=4):
        self.x,self.y=x,y; self.vx,self.vy=vx,vy
        self.color=color; self.damage=damage; self.friendly=friendly; self.radius=radius
        self.life=2.2
    def update(self,dt):
        self.x += self.vx*dt; self.y += self.vy*dt; self.life-=dt
    def draw(self,surf):
        tail=(int(self.x-self.vx*.025),int(self.y-self.vy*.025))
        pygame.draw.line(surf,self.color,tail,(int(self.x),int(self.y)),self.radius*2)
        glow_circle(surf,self.color,(self.x,self.y),self.radius,65)

class Player:
    def __init__(self):
        self.x=W/2; self.y=H*.72; self.r=17
        self.hp=100; self.maxhp=100; self.speed=310
        self.fire_cd=0; self.dash_cd=0; self.dash_time=0; self.invuln=0
        self.weapon=1; self.angle=-math.pi/2
    def update(self,dt,keys,mouse,bullets,particles,shooting):
        dx=(keys[pygame.K_d] or keys[pygame.K_RIGHT])-(keys[pygame.K_a] or keys[pygame.K_LEFT])
        dy=(keys[pygame.K_s] or keys[pygame.K_DOWN])-(keys[pygame.K_w] or keys[pygame.K_UP])
        length=math.hypot(dx,dy)
        if length: dx/=length; dy/=length
        speed=self.speed*(2.35 if self.dash_time>0 else 1)
        self.x=clamp(self.x+dx*speed*dt,30,W-30)
        self.y=clamp(self.y+dy*speed*dt,70,H-30)
        self.fire_cd=max(0,self.fire_cd-dt); self.dash_cd=max(0,self.dash_cd-dt)
        self.dash_time=max(0,self.dash_time-dt); self.invuln=max(0,self.invuln-dt)
        self.angle=math.atan2(mouse[1]-self.y,mouse[0]-self.x)
        if shooting and self.fire_cd<=0:
            spread = [0] if self.weapon==1 else ([-.11,0,.11] if self.weapon==2 else [-.18,-.09,0,.09,.18])
            for off in spread:
                a=self.angle+off
                vx,vy=math.cos(a)*760,math.sin(a)*760
                bullets.append(Bullet(self.x+math.cos(a)*20,self.y+math.sin(a)*20,vx,vy,CYAN,1,True,3))
            self.fire_cd=.18 if self.weapon<3 else .13
        if self.dash_time>0 and random.random()<.8:
            particles.append(Particle(self.x,self.y,(60,220,255),speed=20,life=.22,radius=4))
    def dash(self):
        if self.dash_cd<=0:
            self.dash_cd=1.5; self.dash_time=.22; self.invuln=.34
            return True
        return False
    def draw(self,surf):
        if self.invuln>0 and int(self.invuln*24)%2==0: return
        a=self.angle
        tip=(self.x+math.cos(a)*25,self.y+math.sin(a)*25)
        left=(self.x+math.cos(a+2.45)*18,self.y+math.sin(a+2.45)*18)
        right=(self.x+math.cos(a-2.45)*18,self.y+math.sin(a-2.45)*18)
        glow_circle(surf,CYAN,(self.x,self.y),8,35)
        pygame.draw.polygon(surf,(12,30,55),[tip,left,right])
        pygame.draw.polygon(surf,CYAN,[tip,left,right],2)
        pygame.draw.line(surf,WHITE,(self.x+math.cos(a)*7,self.y+math.sin(a)*7),tip,2)
        flame=(self.x-math.cos(a)*random.randint(12,21),self.y-math.sin(a)*random.randint(12,21))
        pygame.draw.circle(surf,(255,140,65),(int(flame[0]),int(flame[1])),random.randint(3,6))

class Enemy:
    def __init__(self, kind, x, y, galaxy):
        self.kind=kind; self.x=x; self.y=y; self.r={"scout":15,"shooter":18,"tank":27,"hunter":21}.get(kind,15)
        self.hp={"scout":2,"shooter":4,"tank":12,"hunter":5}.get(kind,2)
        self.maxhp=self.hp; self.speed={"scout":100,"shooter":58,"tank":32,"hunter":82}.get(kind,100)
        self.phase=random.random()*6.28; self.fire_cd=random.uniform(.7,1.6); self.color=galaxy["accent"]
        self.score={"scout":100,"shooter":180,"tank":350,"hunter":250}.get(kind,100)
    def update(self,dt,player,enemy_bullets):
        self.phase += dt*2
        dx,dy=player.x-self.x,player.y-self.y
        dist=max(1,math.hypot(dx,dy))
        if self.kind=="shooter":
            if dist>280: self.x+=dx/dist*self.speed*dt; self.y+=dy/dist*self.speed*dt
            elif dist<190: self.x-=dx/dist*self.speed*dt; self.y-=dy/dist*self.speed*dt
            self.fire_cd-=dt
            if self.fire_cd<=0:
                self.fire_cd=1.5
                enemy_bullets.append(Bullet(self.x,self.y,dx/dist*260,dy/dist*260,MAGENTA,12,False,5))
        elif self.kind=="hunter":
            self.x += dx/dist*self.speed*dt
            self.y += dy/dist*self.speed*dt + math.sin(self.phase*2)*20*dt
        else:
            self.x += dx/dist*self.speed*dt
            self.y += dy/dist*self.speed*dt + math.sin(self.phase)*14*dt
    def draw(self,surf):
        x,y=int(self.x),int(self.y)
        c=self.color
        glow_circle(surf,c,(x,y),self.r*.55,35)
        if self.kind=="tank":
            pts=[]
            for i in range(6):
                a=self.phase+i*math.tau/6
                pts.append((int(x+math.cos(a)*self.r),int(y+math.sin(a)*self.r)))
            pygame.draw.polygon(surf,(38,16,48),pts)
            pygame.draw.polygon(surf,c,pts,3)
            pygame.draw.circle(surf,(255,210,90),(x,y),7,2)
        elif self.kind=="shooter":
            pts=[(x,y-self.r),(x+self.r,y),(x,y+self.r),(x-self.r,y)]
            pygame.draw.polygon(surf,(45,12,50),pts)
            pygame.draw.polygon(surf,MAGENTA,pts,2)
            pygame.draw.circle(surf,WHITE,(x,y),4)
        elif self.kind=="hunter":
            pygame.draw.circle(surf,(18,35,50),(x,y),self.r)
            pygame.draw.circle(surf,c,(x,y),self.r,3)
            pygame.draw.line(surf,c,(x-self.r,y),(x+self.r,y),2)
            pygame.draw.line(surf,c,(x,y-self.r),(x,y+self.r),2)
        else:
            pts=[(x,y-self.r),(x+self.r,y+self.r),(x-self.r,y+self.r)]
            pygame.draw.polygon(surf,(18,28,48),pts)
            pygame.draw.polygon(surf,c,pts,3)
            pygame.draw.circle(surf,WHITE,(x,y+2),3)
        # health bar is visible only after damage
        if self.hp<self.maxhp:
            bw=self.r*2
            pygame.draw.rect(surf,(45,25,42),(x-bw/2,y-self.r-9,bw,4))
            pygame.draw.rect(surf,GREEN,(x-bw/2,y-self.r-9,bw*self.hp/self.maxhp,4))

class Boss:
    def __init__(self, galaxy):
        self.x=W/2; self.y=150; self.r=66; self.hp=220; self.maxhp=220
        self.phase=0; self.fire_cd=.8; self.color=galaxy["color"]; self.accent=galaxy["accent"]
        self.name=galaxy["boss"]
    def update(self,dt,player,bullets):
        self.phase+=dt
        self.x=W/2+math.sin(self.phase*.65)*260
        self.y=135+math.sin(self.phase*1.7)*28
        self.fire_cd-=dt
        if self.fire_cd<=0:
            self.fire_cd=.62 if self.hp<self.maxhp*.5 else .9
            dx,dy=player.x-self.x,player.y-self.y
            base=math.atan2(dy,dx)
            count=11 if self.hp<self.maxhp*.5 else 7
            for i in range(count):
                a=base+(i-(count-1)/2)*.16
                sp=245 if i%2==0 else 210
                bullets.append(Bullet(self.x,self.y,math.cos(a)*sp,math.sin(a)*sp,self.accent,14,False,5))
    def draw(self,surf):
        x,y=int(self.x),int(self.y)
        for i in range(3):
            rr=self.r+10+i*8+math.sin(self.phase*3+i)*4
            pygame.draw.circle(surf,self.color,(x,y),int(rr),2)
        pts=[]
        for i in range(8):
            a=self.phase*.3+i*math.tau/8
            rr=self.r if i%2==0 else self.r*.7
            pts.append((int(x+math.cos(a)*rr),int(y+math.sin(a)*rr)))
        pygame.draw.polygon(surf,(28,14,45),pts)
        pygame.draw.polygon(surf,self.color,pts,4)
        pygame.draw.circle(surf,self.accent,(x,y),21,3)
        pygame.draw.circle(surf,WHITE,(x,y),8)
        # boss health bar
        bx,by,bw,bh=300,28,680,14
        pygame.draw.rect(surf,(38,22,42),(bx,by,bw,bh),border_radius=6)
        pygame.draw.rect(surf,self.color,(bx,by,bw*max(0,self.hp)/self.maxhp,bh),border_radius=6)
        pygame.draw.rect(surf,(200,220,255),(bx,by,bw,bh),1,border_radius=6)
        draw_text(surf,self.name, W/2, 14, 15, WHITE, True, True)

def make_background(galaxy):
    surf=pygame.Surface((W,H))
    base=(5,8,20)
    surf.fill(base)
    # atmospheric radial bands
    for i in range(9):
        y=80+i*78
        c=lerp_color(galaxy["accent"],(5,8,20),.85)
        pygame.draw.ellipse(surf,c,(-180,y-100,W+360,180),1)
    if galaxy["kind"]=="city":
        # skyline, layered for a cyberpunk megacity
        random.seed(141)
        for layer,(ymin,ymax,alpha) in enumerate(((450,610,65),(390,550,105),(330,510,160))):
            for x in range(-10,W+30,random.randint(25,48)):
                bw=random.randint(18,42); bh=random.randint(ymin//3,ymax-ymin+90)
                yy=H-bh
                c=galaxy["accent"] if random.random()<.45 else galaxy["color"]
                pygame.draw.rect(surf,tuple(max(0, min(255, int(v*(.35+alpha/240)))) for v in c),(x,yy,bw,bh))
                for wy in range(yy+12,H-8,17):
                    for wx in range(x+5,x+bw-3,10):
                        if random.random()<.55:
                            pygame.draw.rect(surf,lerp_color(c,(255,255,255),.25),(wx,wy,3,5))
        random.seed()
    else:
        # giant alien planet silhouette
        px,py,pr=int(W*.78),int(H*.27),150
        pygame.draw.circle(surf,tuple(int(v*.25) for v in galaxy["color"]),(px,py),pr+7)
        pygame.draw.circle(surf,tuple(int(v*.11) for v in galaxy["accent"]),(px,py),pr)
        pygame.draw.arc(surf,galaxy["color"],(px-pr-35,py-pr*.38,2*(pr+35),pr*.8),.15,2.9,4)
        for i in range(9):
            x=random.randint(0,W); y=random.randint(110,H)
            pygame.draw.circle(surf,tuple(int(v*.2) for v in galaxy["accent"]),(x,y),random.randint(12,35),1)
    # grid floor
    horizon=H*.62
    for y in range(int(horizon),H,22):
        pygame.draw.line(surf,(*galaxy["color"],), (0,y),(W,y),1)
    for x in range(-W,W*2,90):
        pygame.draw.line(surf,galaxy["accent"],(W/2,horizon),(x,H),1)
    # dark vignette strips
    veil=pygame.Surface((W,H),pygame.SRCALPHA)
    pygame.draw.rect(veil,(0,0,0,90),(0,0,W,75))
    pygame.draw.rect(veil,(0,0,0,35),(0,H-90,W,90))
    surf.blit(veil,(0,0))
    return surf

class Game:
    def __init__(self):
        self.state="menu"
        self.stars=[Star() for _ in range(150)]
        self.particles=[]
        self.galaxy_index=0
        self.player=Player()
        self.bullets=[]; self.enemy_bullets=[]; self.enemies=[]
        self.boss=None; self.wave=1; self.score=0; self.combo=1; self.combo_timer=0
        self.kills=0; self.elapsed=0; self.spawn_timer=0; self.shake=0
        self.notice=""; self.notice_timer=0
        self.backgrounds=[make_background(g) for g in GALAXIES]
        self.menu_time=0
        self.end_reason=""
    @property
    def galaxy(self): return GALAXIES[self.galaxy_index]
    def new_run(self,idx):
        self.galaxy_index=idx; self.player=Player()
        self.bullets=[]; self.enemy_bullets=[]; self.enemies=[]; self.particles=[]
        self.boss=None; self.wave=1; self.score=0; self.combo=1; self.combo_timer=0
        self.kills=0; self.elapsed=0; self.spawn_timer=.8; self.shake=0
        self.notice="RIFT STABLE // SECTOR ENTRY"; self.notice_timer=2.4
        self.state="playing"
    def notify(self,msg):
        self.notice=msg; self.notice_timer=2
    def damage_player(self,amount):
        if self.player.invuln>0: return
        self.player.hp=max(0,self.player.hp-amount)
        self.player.invuln=.65; self.shake=9
        burst(self.particles,self.player.x,self.player.y,RED,14)
        if self.player.hp<=0:
            self.state="gameover"; self.end_reason="SIGNAL LOST"
    def update(self,dt):
        self.menu_time+=dt
        for s in self.stars: s.update(dt,1 if self.state=="playing" else .35)
        if self.state!="playing": return
        self.elapsed+=dt
        keys=pygame.key.get_pressed()
        mouse=pygame.mouse.get_pos()
        self.player.update(dt,keys,mouse,self.bullets,self.particles,pygame.mouse.get_pressed()[0] or keys[pygame.K_SPACE])
        if self.combo_timer>0: self.combo_timer-=dt
        else: self.combo=1
        self.shake=max(0,self.shake-dt*24)
        self.notice_timer=max(0,self.notice_timer-dt)
        self.spawn_timer-=dt
        # A boss appears every 5 waves. The boss replaces normal spawns until defeated.
        if self.boss is None and self.wave%5==0 and self.spawn_timer<=0:
            self.boss=Boss(self.galaxy); self.notify("ANOMALY DETECTED // BOSS SIGNATURE")
        elif self.boss is None and self.spawn_timer<=0 and len(self.enemies)<min(5+self.wave,13):
            kind=random.choices(["scout","shooter","tank","hunter"],[48,23,12,17])[0]
            x=random.randint(40,W-40); y=random.randint(-70,-25)
            self.enemies.append(Enemy(kind,x,y,self.galaxy))
            self.spawn_timer=max(.28,1.05-self.wave*.045)
        for b in self.bullets+self.enemy_bullets: b.update(dt)
        self.bullets=[b for b in self.bullets if b.life>0 and -40<b.x<W+40 and -40<b.y<H+40]
        self.enemy_bullets=[b for b in self.enemy_bullets if b.life>0 and -40<b.x<W+40 and -40<b.y<H+40]
        for e in self.enemies: e.update(dt,self.player,self.enemy_bullets)
        if self.boss: self.boss.update(dt,self.player,self.enemy_bullets)
        # Player bullets can only add score by destroying targets. No score deductions exist.
        for b in self.bullets[:]:
            targets=self.enemies[:]+([self.boss] if self.boss else [])
            for target in targets:
                if math.hypot(b.x-target.x,b.y-target.y)<target.r+b.radius:
                    target.hp-=b.damage
                    if b in self.bullets: self.bullets.remove(b)
                    if target.hp<=0:
                        if target is self.boss:
                            self.score+=2500; self.kills+=1; burst(self.particles,target.x,target.y,self.galaxy["color"],90)
                            self.boss=None; self.wave+=1; self.spawn_timer=2
                            self.player.hp=min(self.player.maxhp,self.player.hp+20)
                            self.notify("BOSS DEFEATED // +2500 // REPAIR +20")
                        else:
                            if target in self.enemies: self.enemies.remove(target)
                            gain=target.score*self.combo
                            self.score+=gain; self.kills+=1
                            self.combo=min(8,self.combo+1); self.combo_timer=2.5
                            burst(self.particles,target.x,target.y,target.color,18)
                            if random.random()<.12:
                                self.player.hp=min(self.player.maxhp,self.player.hp+8)
                                self.notify("NANITE REPAIR // +8 HP")
                    break
        # Enemy collision / projectiles damage health, NEVER score.
        for e in self.enemies[:]:
            if math.hypot(e.x-self.player.x,e.y-self.player.y)<e.r+self.player.r:
                self.damage_player(15)
                if e in self.enemies:
                    self.enemies.remove(e); burst(self.particles,e.x,e.y,RED,10)
        for b in self.enemy_bullets[:]:
            if math.hypot(b.x-self.player.x,b.y-self.player.y)<b.radius+self.player.r:
                self.damage_player(b.damage)
                if b in self.enemy_bullets: self.enemy_bullets.remove(b)
        # Wave progression is kill-based and explicitly displayed.
        if self.boss is None and self.wave%5!=0 and self.kills >= self.wave*8:
            self.wave+=1
            if self.wave%5==0: self.notify("SECTOR CLEAR // BOSS GATE OPEN")
            else: self.notify(f"WAVE {self.wave} // THREAT LEVEL RISING")
        for p in self.particles: p.update(dt)
        self.particles=[p for p in self.particles if p.life>0]
    def draw_background(self):
        bg=self.backgrounds[self.galaxy_index]
        ox=random.uniform(-self.shake,self.shake) if self.shake else 0
        oy=random.uniform(-self.shake,self.shake) if self.shake else 0
        SCREEN.blit(bg,(ox,oy))
        for s in self.stars: s.draw(SCREEN, self.galaxy["color"])
        # drifting luminous dust
        for i in range(10):
            x=(i*137+self.menu_time*18)%W
            y=(i*83+self.menu_time*11)%H
            pygame.draw.circle(SCREEN,self.galaxy["accent"],(int(x),int(y)),1)
    def draw_hud(self):
        panel(SCREEN,(22,18,265,98),(5,10,26,220),self.galaxy["color"])
        draw_text(SCREEN,"PILOT // R-07",40,31,15,self.galaxy["color"],True)
        draw_text(SCREEN,f"HP  {int(self.player.hp):03d} / 100",40,54,18,WHITE,True)
        pygame.draw.rect(SCREEN,(40,45,65),(40,81,210,8),border_radius=4)
        hpw=210*self.player.hp/self.player.maxhp
        pygame.draw.rect(SCREEN,GREEN if self.player.hp>35 else RED,(40,81,hpw,8),border_radius=4)
        panel(SCREEN,(W-285,18,263,98),(5,10,26,220),self.galaxy["accent"])
        draw_text(SCREEN,"COMBAT RECORD",W-265,31,15,self.galaxy["accent"],True)
        draw_text(SCREEN,f"SCORE  {self.score:,}",W-265,54,19,WHITE,True)
        draw_text(SCREEN,f"WAVE {self.wave:02d}   KILLS {self.kills:03d}",W-265,81,13,MUTED)
        draw_text(SCREEN,f"{self.galaxy['name']}  //  {self.galaxy['subtitle']}",W/2,H-25,14,self.galaxy["color"],True,True)
        if self.combo>1 and self.combo_timer>0:
            draw_text(SCREEN,f"COMBO x{self.combo}",W/2,94,24,GOLD,True,True)
        if self.player.dash_cd>0:
            draw_text(SCREEN,f"DASH {self.player.dash_cd:.1f}s",W/2,H-52,13,MUTED,False,True)
        else:
            draw_text(SCREEN,"DASH READY [SHIFT]",W/2,H-52,13,CYAN,True,True)
        draw_text(SCREEN,"WASD MOVE  •  MOUSE AIM  •  CLICK/SPACE FIRE  •  SHIFT DASH  •  P PAUSE",W/2,H-6,10,(120,145,170),False,True)
        if self.notice_timer>0:
            panel(SCREEN,(W/2-260,126,520,42),(7,15,32,210),self.galaxy["color"])
            draw_text(SCREEN,self.notice,W/2,147,15,WHITE,True,True)
    def draw(self):
        self.draw_background()
        if self.state=="menu": self.draw_menu()
        elif self.state=="select": self.draw_select()
        elif self.state=="playing":
            for b in self.bullets: b.draw(SCREEN)
            for b in self.enemy_bullets: b.draw(SCREEN)
            for e in self.enemies: e.draw(SCREEN)
            if self.boss: self.boss.draw(SCREEN)
            for p in self.particles: p.draw(SCREEN)
            self.player.draw(SCREEN)
            self.draw_hud()
        elif self.state=="pause":
            self.draw_game_scene()
            self.overlay("SYSTEM PAUSED","The rift is holding its breath.","Press P to resume  •  ESC to return to galaxy select")
        elif self.state=="gameover":
            self.draw_game_scene()
            self.overlay("SIGNAL LOST",f"FINAL SCORE  {self.score:,}   //   KILLS {self.kills}","ENTER: retry galaxy    •    ESC: galaxy select")
    def draw_game_scene(self):
        for b in self.bullets: b.draw(SCREEN)
        for b in self.enemy_bullets: b.draw(SCREEN)
        for e in self.enemies: e.draw(SCREEN)
        if self.boss: self.boss.draw(SCREEN)
        for p in self.particles: p.draw(SCREEN)
        self.player.draw(SCREEN); self.draw_hud()
    def overlay(self,title,subtitle,footer):
        veil=pygame.Surface((W,H),pygame.SRCALPHA); veil.fill((2,4,14,190)); SCREEN.blit(veil,(0,0))
        draw_text(SCREEN,title,W/2,300,48,RED if "LOST" in title else CYAN,True,True)
        draw_text(SCREEN,subtitle,W/2,370,20,WHITE,False,True)
        draw_text(SCREEN,footer,W/2,445,15,MUTED,False,True)
    def draw_menu(self):
        g=self.galaxy
        # Animated portal
        cx,cy=W/2,H*.38
        for i in range(6):
            r=95+i*24+math.sin(self.menu_time*1.7+i)*7
            pygame.draw.ellipse(SCREEN,g["color"] if i%2==0 else g["accent"],(cx-r,cy-r*.52,2*r,r*1.04),2)
        for i in range(34):
            a=self.menu_time*.3+i*math.tau/34
            r=120+22*math.sin(i*4+self.menu_time)
            x=cx+math.cos(a)*r; y=cy+math.sin(a)*r*.53
            pygame.draw.circle(SCREEN,g["color"] if i%3 else WHITE,(int(x),int(y)),2)
        draw_text(SCREEN,"R I F T B O U N D",W/2,85,44,WHITE,True,True)
        draw_text(SCREEN,"CHRONICLES OF THE FRACTURED SKY",W/2,132,16,g["color"],True,True)
        draw_text(SCREEN,"SEVEN GALAXIES. ONE COLLAPSING REALITY.",W/2,cy+120,16,MUTED,False,True)
        panel(SCREEN,(W/2-240,cy+165,480,72),(5,12,28,220),g["color"])
        draw_text(SCREEN,"[ ENTER ]  INITIATE RIFT DIVE",W/2,cy+189,19,WHITE,True,True)
        draw_text(SCREEN,"[ G ] GALAXY SELECT     [ ESC ] QUIT",W/2,cy+218,12,MUTED,False,True)
        draw_text(SCREEN,"A procedural neon action game • No score penalties • All sectors unlocked",W/2,H-32,13,(130,155,180),False,True)
        # tiny story blurb
        panel(SCREEN,(70,H-155,360,90),(4,10,25,205),g["accent"])
        draw_text(SCREEN,"ARCHIVE // FRAGMENT 001",90,H-137,12,g["accent"],True)
        draw_text(SCREEN,"Reality is not breaking.",90,H-112,15,WHITE)
        draw_text(SCREEN,"Someone is editing it.",90,H-90,15,WHITE)
    def draw_select(self):
        draw_text(SCREEN,"RIFT NAVIGATOR",W/2,44,34,WHITE,True,True)
        draw_text(SCREEN,"CHOOSE A GALAXY // ALL SECTORS UNLOCKED FOR TESTING",W/2,83,14,CYAN,True,True)
        # 4 + 3 cards
        for i,g in enumerate(GALAXIES):
            col=i%4; row=i//4
            x=38+col*305; y=135+row*245
            w,h=280,205
            active=i==self.galaxy_index
            border=g["color"] if active else tuple(int(c*.55) for c in g["accent"])
            panel(SCREEN,(x,y,w,h),(5,12,29,225),border,2 if active else 1)
            # galaxy thumbnail
            cx=x+w/2; cy=y+67
            for j in range(4):
                rr=17+j*12+math.sin(self.menu_time*2+j+i)*2
                pygame.draw.ellipse(SCREEN,g["color"] if j%2==0 else g["accent"],(cx-rr,cy-rr*.55,rr*2,rr*1.1),2)
            for j in range(12):
                a=j*math.tau/12+self.menu_time*.2
                pygame.draw.circle(SCREEN,g["color"],(int(cx+math.cos(a)*55),int(cy+math.sin(a)*28)),2)
            draw_text(SCREEN,f"{i+1:02d}  {g['name']}",x+16,y+119,17,WHITE,True)
            draw_text(SCREEN,g["subtitle"],x+16,y+145,11,g["color"],True)
            draw_text(SCREEN,g["desc"],x+16,y+166,10,MUTED)
            draw_text(SCREEN,"[ ENTER ]" if active else f"[ {i+1} ] SELECT",x+w-18,y+h-22,10,g["color"],True,False).right
        draw_text(SCREEN,"1–7 SELECT  •  ENTER DEPLOY  •  ESC BACK",W/2,H-34,14,MUTED,True,True)
    def handle_event(self,event):
        if event.type==pygame.QUIT: pygame.quit(); sys.exit()
        if event.type==pygame.KEYDOWN:
            if self.state=="menu":
                if event.key==pygame.K_RETURN: self.state="select"
                elif event.key==pygame.K_g: self.state="select"
                elif event.key==pygame.K_ESCAPE: pygame.quit(); sys.exit()
            elif self.state=="select":
                if pygame.K_1<=event.key<=pygame.K_7: self.galaxy_index=event.key-pygame.K_1
                elif event.key==pygame.K_RETURN: self.new_run(self.galaxy_index)
                elif event.key==pygame.K_ESCAPE: self.state="menu"
            elif self.state=="playing":
                if event.key==pygame.K_ESCAPE: self.state="select"
                elif event.key==pygame.K_p: self.state="pause"
                elif event.key in (pygame.K_LSHIFT,pygame.K_RSHIFT):
                    if self.player.dash(): self.notify("PHASE DASH // INVULNERABILITY ACTIVE")
            elif self.state=="pause":
                if event.key==pygame.K_p: self.state="playing"
                elif event.key==pygame.K_ESCAPE: self.state="select"
            elif self.state=="gameover":
                if event.key==pygame.K_RETURN: self.new_run(self.galaxy_index)
                elif event.key==pygame.K_ESCAPE: self.state="select"

def main():
    game=Game()
    while True:
        dt=min(CLOCK.tick(FPS)/1000, .035)
        for event in pygame.event.get(): game.handle_event(event)
        game.update(dt)
        game.draw()
        pygame.display.flip()

if __name__=="__main__":
    main()
