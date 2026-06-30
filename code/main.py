import pygame
from os.path import join
from random import randint,uniform

class Player(pygame.sprite.Sprite):
    def __init__(self,groups):
        super().__init__(groups)
        self.image=pygame.image.load('images/player.png').convert_alpha()
        self.rect=self.image.get_frect(center=(WINDOW_WIDTH/2,WINDOW_HEIGHT/2))
        self.direction= pygame.Vector2()
        self.speed=300

        #cooldown
        self.can_shoot=True
        self.laser_shoot_time=0
        self.laser_cooldown=2000

    

        #mask
        self.mask=pygame.mask.from_surface(self.image)
        
        
    def laser_timer(self):
        if not self.can_shoot:
            current_time=pygame.time.get_ticks()
            if current_time - self.laser_shoot_time >= self.laser_cooldown:
                self.can_shoot=True

    def update(self, dt): 
        keys=pygame.key.get_pressed()
        self.direction.x=int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])    
        self.direction.y=int(keys[pygame.K_DOWN]) - int(keys[pygame.K_UP   ])     
        self.direction= self.direction.normalize() if self.direction else self.direction
        self.rect.center += self.direction * self.speed * dt

        recent_key = pygame.key.get_pressed()
        if recent_key[pygame.K_SPACE] and self.can_shoot:
            laser=Laser(laser_surf,self.rect.midtop,(all_sprites,laser_sprites))
            self.can_shoot=False
            self.laser_shoot_time=pygame.time.get_ticks()
            laser_sound.play()
            
        self.laser_timer()    
            

class Star(pygame.sprite.Sprite):
    def __init__(self,groups,surf):
        super().__init__(groups)
        self.image=surf
        self.rect=self.image.get_frect(center=(randint(0, WINDOW_WIDTH), randint(0, WINDOW_HEIGHT)))

class Laser(pygame.sprite.Sprite):
    def __init__(self,surf,pos,groups):
        super().__init__(groups)
        self.image=surf
        self.rect=self.image.get_rect(midbottom=pos)

    def update(self, dt):
        self.rect.centery -= 550 * dt
        if self.rect.bottom < 0:
            self.kill()
            
class Meteor(pygame.sprite.Sprite):
    def __init__(self,surf,pos,groups):
        super().__init__(groups)
        self.image=surf
        self.original_surf=surf
        self.rect=self.image.get_rect(center=pos)
        self.start_time=pygame.time.get_ticks()
        self.lifetime=2000
        self.direction=pygame.Vector2(uniform(-0.5,0.5),1)
        self.speed=randint(400,500)
        self.rotation_speed=randint(40,80)
        self.rotation=0

    def update(self, dt):
        self.rect.center += self.direction * self.speed * dt
        if pygame.time.get_ticks() - self.start_time >= self.lifetime:
            self.kill()
        self.rotation += self.rotation_speed * dt       
        self.image=pygame.transform.rotozoom(self.original_surf,self.rotation,1)      
        self.rect=self.image.get_frect(center=self.rect.center)  

class animatedexplosion(pygame.sprite.Sprite):
    def __init__(self,frames, pos, groups):
        super().__init__(groups)
        self.frames=frames
        self.frames_index=0
        self.image = self.frames[self.frames_index]
        self.rect = self.image.get_rect(center=pos)

    def update(self, dt):
        self.frames_index += 20 * dt
        if self.frames_index >= len(self.frames):
            self.kill()
        self.image=self.frames[ int(self.frames_index) % len(self.frames) ]
        

def collisions():
    global running,score

    collision_sprites= pygame.sprite.spritecollide(player,meteor_sprites,True,pygame.sprite.collide_mask)
    if collision_sprites:
        print(collision_sprites[0])
    
    for laser in laser_sprites:
       collided_sprites= pygame.sprite.spritecollide(laser,meteor_sprites,True)
       if collided_sprites:
           laser.kill()
           score += len(collided_sprites)
           animatedexplosion(explosion_frames,laser.rect.midtop,all_sprites)
           explosion_sound.play()

def display_score():
    text_surface = font.render(f'Score: {score}', True, '#14c978')
    text_rect = text_surface.get_frect(midbottom=(WINDOW_WIDTH/2, WINDOW_HEIGHT-50))
    display_surface.blit(text_surface, text_rect)
    pygame.draw.rect(display_surface, "#fcfcfc",
                     text_rect.inflate(20,10).move(0,-8), 5, 10)

#General setup
pygame.init()
WINDOW_WIDTH, WINDOW_HEIGHT = 1280, 720
display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Space Shooter")
running = True
clock = pygame.time.Clock()

score=0

#import
star_surf=pygame.image.load('images/star.png').convert_alpha()
meteor_surf=pygame.image.load('images/meteor.png').convert_alpha()
laser_surf=pygame.image.load('images/laser.png').convert_alpha()
font=pygame.font.Font(join('images', 'Oxanium-Bold.ttf'), 50)
text_surface=font.render('text',True,'#14c978')
explosion_frames=[pygame.image.load(join('images','explosion',f'{i}.png')).convert_alpha() for i in range(20)]

laser_sound=pygame.mixer.Sound(join('audio','laser.wav'))
laser_sound.set_volume(0.5)
explosion_sound=pygame.mixer.Sound(join('audio','explosion.wav'))
explosion_sound.set_volume(0.5)
game_music=pygame.mixer.Sound(join('audio','game_music.wav'))
game_music.set_volume(0.5)
game_music.play(loops=-1)

#sprites

all_sprites = pygame.sprite.Group()
meteor_sprites = pygame.sprite.Group()
laser_sprites = pygame.sprite.Group()
for i in range(20):
    Star(all_sprites, star_surf)
player=Player(all_sprites)

#custom event->meteor shower
meteor_event=pygame.event.custom_type()
pygame.time.set_timer(meteor_event, 500)

while running:
    dt = clock.tick()/1000
    #event loop
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
              running = False
        if event.type==meteor_event:
                x=randint(0,WINDOW_WIDTH)
                y=randint(0,WINDOW_HEIGHT)
                Meteor(meteor_surf,(x,y),(all_sprites,meteor_sprites))
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            Laser(laser_surf, player.rect.midtop, (all_sprites, laser_sprites))        
        
          
   #update
    all_sprites.update(dt)    
    
           
        

    #drawing the game
    display_surface.fill('#3c1c8c')
    all_sprites.draw(display_surface)
    collisions()
    display_score()  

    #draw test

    pygame.display.update()

pygame.quit()

    