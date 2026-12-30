// Linux platform adapter. Blood owns the PTY, VT state and cell layout.
#include <SDL2/SDL.h>
#include <cairo/cairo.h>
#include <poll.h>
#include <unistd.h>
#include <errno.h>
#include <string.h>
#include <stdint.h>

enum { CW=10, CH=20, PAD=10 };
static SDL_Window *window;
static SDL_Surface *pixels;
static cairo_t *canvas;
static SDL_Thread *reader;
static int control[2]={-1,-1}, master;
static int waiting;

static void release_canvas(void) {
    if(canvas) cairo_destroy(canvas);
    canvas=NULL;
    if(pixels) SDL_FreeSurface(pixels);
    pixels=NULL;
}
static int resize_canvas(void) {
    int w,h;
    SDL_GetWindowSize(window,&w,&h);
    if(w<40 || h<40 || w>8192 || h>8192) return 0;
    release_canvas();
    pixels=SDL_CreateRGBSurfaceWithFormat(0,w,h,32,SDL_PIXELFORMAT_XRGB8888);
    if(!pixels) return 0;
    cairo_surface_t *surface=cairo_image_surface_create_for_data(
        pixels->pixels,CAIRO_FORMAT_RGB24,w,h,pixels->pitch);
    canvas=cairo_create(surface);
    cairo_surface_destroy(surface);
    cairo_set_source_rgb(canvas,16./255,20./255,28./255);
    cairo_paint(canvas);
    cairo_select_font_face(canvas,"monospace",CAIRO_FONT_SLANT_NORMAL,CAIRO_FONT_WEIGHT_NORMAL);
    cairo_set_font_size(canvas,16);
    return cairo_status(canvas)==CAIRO_STATUS_SUCCESS;
}
int ins_open(void) {
    SDL_SetHint(SDL_HINT_VIDEO_X11_NET_WM_BYPASS_COMPOSITOR,"0");
    if(SDL_Init(SDL_INIT_VIDEO)) goto failed;
    window=SDL_CreateWindow("Insane Terminal",SDL_WINDOWPOS_CENTERED,
        SDL_WINDOWPOS_CENTERED,980,580,SDL_WINDOW_RESIZABLE);
    if(!window || !resize_canvas() || pipe(control)) goto failed;
    SDL_SetWindowMinimumSize(window,220,100);
    SDL_StartTextInput();
    return 1;
failed:
    SDL_Log("insane-terminal: %s",SDL_GetError());
    return 0;
}
uint64_t ins_width(void) { return (pixels->w-2*PAD)/CW; }
uint64_t ins_height(void) { return (pixels->h-2*PAD)/CH; }

static void ink(uint32_t c) {
    cairo_set_source_rgb(canvas,(c>>16)/255.,((c>>8)&255)/255.,(c&255)/255.);
}
void ins_cell(uint64_t x,uint64_t y,uint32_t fg,uint32_t bg,const char *s,size_t len) {
    int px=PAD+x*CW, py=PAD+y*CH;
    ink(bg);
    cairo_rectangle(canvas,px,py,CW,CH);
    cairo_fill(canvas);
    if(!len || len>255 || (len==1 && s[0]==' ')) return;
    char glyph[256];
    memcpy(glyph,s,len);
    glyph[len]=0;
    ink(fg);
    cairo_move_to(canvas,px,py+16);
    cairo_show_text(canvas,glyph);
}
void ins_present(uint64_t x,uint64_t y) {
    SDL_Surface *out=SDL_GetWindowSurface(window);
    if(!out) return;
    cairo_surface_flush(cairo_get_target(canvas));
    SDL_BlitSurface(pixels,NULL,out,NULL);
    SDL_Rect cursor={PAD+(int)x*CW,PAD+(int)y*CH,2,CH};
    SDL_FillRect(out,&cursor,SDL_MapRGB(out->format,150,209,255));
    SDL_UpdateWindowSurface(window);
}

// At most one pending PTY notification. Sleep until acknowledged or closed.
static int wake_on_data(void *unused) {
    (void)unused;
    struct pollfd fds[]={{control[0],POLLIN,0},{master,POLLIN,0}};
    for(;;) {
        if(poll(fds,2,-1)<0) { if(errno==EINTR) continue; return 1; }
        if(fds[0].revents) return 0;
        SDL_Event ev={.type=SDL_USEREVENT};
        while(SDL_PushEvent(&ev)!=1) {
            if(poll(fds,1,10)>0) return 0;
        }
        char ack;
        ssize_t n;
        do n=read(control[0],&ack,1); while(n<0 && errno==EINTR);
        if(n!=1 || ack!='a') return 0;
    }
}
static int key(SDL_Keysym k,char *dst) {
    if((k.mod & KMOD_CTRL) && k.sym>=SDLK_a && k.sym<=SDLK_z) {
        dst[0]=k.sym-SDLK_a+1;
        return 1;
    }
    const char *s="";
    switch(k.sym) {
    case SDLK_KP_ENTER: case SDLK_RETURN: s="\r"; break;
    case SDLK_TAB: s="\t"; break;
    case SDLK_ESCAPE: s="\033"; break;
    case SDLK_BACKSPACE: s="\177"; break;
    case SDLK_UP: s="\033[A"; break;
    case SDLK_DOWN: s="\033[B"; break;
    case SDLK_RIGHT: s="\033[C"; break;
    case SDLK_LEFT: s="\033[D"; break;
    case SDLK_HOME: s="\033[H"; break;
    case SDLK_END: s="\033[F"; break;
    case SDLK_DELETE: s="\033[3~"; break;
    case SDLK_PAGEUP: s="\033[5~"; break;
    case SDLK_PAGEDOWN: s="\033[6~"; break;
    }
    memcpy(dst,s,strlen(s));
    return (int)strlen(s);
}
int ins_next(int fd,char *dst,size_t cap) {
    if(fd<0 || cap<SDL_TEXTINPUTEVENT_TEXT_SIZE) return -1;
    if(!reader) {
        master=fd;
        reader=SDL_CreateThread(wake_on_data,"pty-ready",NULL);
        return reader ? -2 : -1;
    }
    if(waiting) {
        if(write(control[1],"a",1)!=1) return -1;
        waiting=0;
    }
    SDL_Event ev;
    while(SDL_WaitEvent(&ev)) {
        switch(ev.type) {
        case SDL_QUIT: return -1;
        case SDL_USEREVENT: waiting=1; return 0;
        case SDL_WINDOWEVENT:
            if(ev.window.event==SDL_WINDOWEVENT_SIZE_CHANGED) return resize_canvas() ? -2 : -1;
            if(ev.window.event==SDL_WINDOWEVENT_EXPOSED) return -3;
            break;
        case SDL_TEXTINPUT: {
            size_t n=strlen(ev.text.text);
            if(n) { memcpy(dst,ev.text.text,n); return (int)n; }
            break;
        }
        case SDL_KEYDOWN: {
            int n=key(ev.key.keysym,dst);
            if(n) return n;
            break;
        }
        }
    }
    return -1;
}
void ins_close(void) {
    close(control[1]);
    if(reader) SDL_WaitThread(reader,NULL);
    close(control[0]);
    release_canvas();
    SDL_DestroyWindow(window);
    SDL_Quit();
}
