import pygame
import sys
import math
from tools import draw_line, draw_rect, draw_circle, flood_fill

pygame.init()

SCREEN_W     = 900
SCREEN_H     = 650
TOOLBAR_H    = 70
CANVAS_TOP   = TOOLBAR_H
CANVAS_H     = SCREEN_H - TOOLBAR_H
CANVAS_RECT  = pygame.Rect(0, CANVAS_TOP, SCREEN_W, CANVAS_H)

BLACK   = (0,0,0)
WHITE   = (255,255,255)
LT_GRAY = (230,230,230)
MID_GRY = (160,160,160)
DK_GRAY = (80,80,80)

PALETTE = [
    (0,0,0),(255,255,255),(220,30,30),(30,180,30),
    (30,80,220),(255,220,0),(255,130,0),(140,0,200),
    (0,200,200),(255,0,180),(120,80,40),(100,100,100),
    (255,160,180),(0,100,60)
]

PENCIL="pencil"
RECTANGLE="rectangle"
CIRCLE="circle"
ERASER="eraser"
LINE="line"
FILL="fill"
TEXT="text"

TOOLS=[PENCIL,RECTANGLE,CIRCLE,ERASER,LINE,FILL,TEXT]
ICONS=["✏ Pencil","▭ Rect","◯ Circle","⌫ Eraser","／ Line","🪣 Fill","T Text"]

screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
pygame.display.set_caption("Paint")
clock  = pygame.time.Clock()
font   = pygame.font.SysFont("Arial", 15, bold=True)
small  = pygame.font.SysFont("Arial", 13)


class PaintApp:
    def __init__(self):
        self.canvas = pygame.Surface((SCREEN_W, CANVAS_H))
        self.canvas.fill(WHITE)

        self.color = BLACK
        self.tool = PENCIL
        self.brush_size = 5
        self.eraser_size = 20

        self.drawing=False
        self.start_pos=None
        self.prev_pos=None
        self._snapshot=None

        self.typing=False
        self.text=""
        self.text_pos=(0,0)

    def handle(self,event):
        if event.type == pygame.KEYDOWN:
            import datetime

            if event.key == pygame.K_s:
                name = datetime.datetime.now().strftime("img_%H%M%S.png")
                pygame.image.save(self.canvas, name)
                print("Saved:", name)

            if self.typing:
                if event.key == pygame.K_RETURN:
                    surf = font.render(self.text, True, self.color)
                    self.canvas.blit(surf, self.text_pos)
                    self.typing=False
                    self.text=""
                elif event.key == pygame.K_ESCAPE:
                    self.typing=False
                    self.text=""
                elif event.key == pygame.K_BACKSPACE:
                    self.text=self.text[:-1]
                else:
                    self.text+=event.unicode

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._on_press(event.pos)

        elif event.type == pygame.MOUSEMOTION and self.drawing:
            self._on_drag(event.pos)

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self._on_release(event.pos)

    def _on_press(self,pos):
        mx,my=pos

        if my < TOOLBAR_H:
            self._toolbar_click(mx,my)
            return

        cp=(mx,my-CANVAS_TOP)
        self.drawing=True
        self.start_pos=cp
        self.prev_pos=cp

        if self.tool == PENCIL:
            pygame.draw.circle(self.canvas,self.color,cp,self.brush_size)

        elif self.tool == ERASER:
            pygame.draw.circle(self.canvas,WHITE,cp,self.eraser_size)

        elif self.tool in (RECTANGLE,CIRCLE,LINE):
            self._snapshot=self.canvas.copy()

        elif self.tool == FILL:
            flood_fill(self.canvas,cp[0],cp[1],self.color,SCREEN_W,CANVAS_H)
            return

        elif self.tool == TEXT:
            self.typing=True
            self.text_pos=cp
            return

    def _on_drag(self,pos):
        mx,my=pos
        cx=max(0,min(SCREEN_W-1,mx))
        cy=max(CANVAS_TOP,min(SCREEN_H-1,my))
        cp=(cx,cy-CANVAS_TOP)

        if self.tool == PENCIL:
            draw_line(self.canvas,self.color,self.prev_pos,cp,self.brush_size*2)
            pygame.draw.circle(self.canvas,self.color,cp,self.brush_size)
            self.prev_pos=cp

        elif self.tool == ERASER:
            pygame.draw.circle(self.canvas,WHITE,cp,self.eraser_size)

        elif self.tool == LINE:
            self.canvas.blit(self._snapshot,(0,0))
            draw_line(self.canvas,self.color,self.start_pos,cp,self.brush_size)

        elif self.tool in (RECTANGLE,CIRCLE):
            self.canvas.blit(self._snapshot,(0,0))
            self._draw_shape(self.start_pos,cp,self.canvas)

    def _on_release(self,pos):
        if not self.drawing:
            return

        mx,my=pos
        cp=(mx,my-CANVAS_TOP)

        if self.tool in (RECTANGLE,CIRCLE):
            self.canvas.blit(self._snapshot,(0,0))
            self._draw_shape(self.start_pos,cp,self.canvas)

        self.drawing=False
        self.start_pos=None
        self.prev_pos=None
        self._snapshot=None

    def _draw_shape(self,p1,p2,surface):
        x1,y1=p1
        x2,y2=p2

        if self.tool == RECTANGLE:
            draw_rect(surface,self.color,x1,y1,x2,y2)

        elif self.tool == CIRCLE:
            draw_circle(surface,self.color,x1,y1,x2,y2)

    def _toolbar_click(self,mx,my):
        for i,col in enumerate(PALETTE):
            sx=10+i*38
            if sx<=mx<=sx+32 and 6<=my<=34:
                self.color=col
                return

        for i,tool in enumerate(TOOLS):
            tx=10+i*100
            if tx<=mx<=tx+92 and 38<=my<=62:
                self.tool=tool
                return

        # brush
        if 628 <= mx <= 650 and 6 <= my <= 28:
            self.brush_size = max(1, self.brush_size - 1)
        elif 654 <= mx <= 676 and 6 <= my <= 28:
            self.brush_size = min(40, self.brush_size + 1)

        # eraser
        if 628 <= mx <= 650 and 36 <= my <= 58:
            self.eraser_size = max(5, self.eraser_size - 2)
        elif 654 <= mx <= 676 and 36 <= my <= 58:
            self.eraser_size = min(60, self.eraser_size + 2)

        # clear
        if SCREEN_W-90<=mx<=SCREEN_W-10 and 20<=my<=50:
            self.canvas.fill(WHITE)

    def draw(self,surface):
        surface.blit(self.canvas,(0,CANVAS_TOP))

        pygame.draw.rect(surface,LT_GRAY,(0,0,SCREEN_W,TOOLBAR_H))
        pygame.draw.line(surface,MID_GRY,(0,TOOLBAR_H),(SCREEN_W,TOOLBAR_H),2)

        # colors
        for i,col in enumerate(PALETTE):
            sx=10+i*38
            pygame.draw.rect(surface,col,(sx,6,32,28))
            border = BLACK if col == self.color else DK_GRAY
            pygame.draw.rect(surface,border,(sx,6,32,28),2)

        # tools
        for i,(tool,icon) in enumerate(zip(TOOLS,ICONS)):
            tx=10+i*100
            btn = (90,140,240) if tool==self.tool else (190,190,190)
            pygame.draw.rect(surface,btn,(tx,38,92,26),border_radius=4)
            lbl=font.render(icon,True,WHITE if tool==self.tool else BLACK)
            surface.blit(lbl,(tx+10,44))

        # sizes
        self._draw_size_control(surface,550,6,"Brush",self.brush_size)
        self._draw_size_control(surface,550,36,"Ersr",self.eraser_size)

        # color preview
        pygame.draw.rect(surface,self.color,(SCREEN_W-100,8,42,42))
        pygame.draw.rect(surface,BLACK,(SCREEN_W-100,8,42,42),2)

        # clear
        pygame.draw.rect(surface,(210,60,60),(SCREEN_W-90,20,74,28),border_radius=5)
        ct=font.render("Clear",True,WHITE)
        surface.blit(ct,(SCREEN_W-70,25))

        if self.typing:
            surf=font.render(self.text,True,self.color)
            surface.blit(surf,(self.text_pos[0],self.text_pos[1]+CANVAS_TOP))

    def _draw_size_control(self,surface,x,y,label,value):
        lbl=small.render(f"{label}: {value}",True,DK_GRAY)
        surface.blit(lbl,(x,y+2))

        pygame.draw.rect(surface,MID_GRY,(x+78,y,22,22))
        surface.blit(font.render("-",True,BLACK),(x+83,y+2))

        pygame.draw.rect(surface,MID_GRY,(x+104,y,22,22))
        surface.blit(font.render("+",True,BLACK),(x+108,y+2))


def main():
    app=PaintApp()

    while True:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                pygame.quit(); sys.exit()
            app.handle(event)

        screen.fill(WHITE)
        app.draw(screen)
        pygame.display.flip()


if __name__=="__main__":
    main()