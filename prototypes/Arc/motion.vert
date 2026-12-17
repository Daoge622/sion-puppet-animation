#version 330
uniform float t,life,wind,blink,cloth;
uniform vec4 lift,drag,trim;
uniform int part;
in vec2 pos;
out vec2 uv;
out float strain;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float G(float v){return exp(-v*v);}
vec2 turn(vec2 r,float ang){
 float c=cos(ang)-1.,s=sin(ang);
 return mat2(c,s,-s,c)*r;
}
void main(){
 float x=pos.x,y=pos.y;
 uv=pos/vec2(1024,640);
 float b=life*(.83*sin(3.*t-.5+.23*sin(t))+.12*sin(6.*t-.9)+.12*sin(t));
 float tilt=life*(.009*sin(t-.6)+.005*sin(3.*t-1.2)-.003*blink);
 float sway=life*(2.7*sin(t-.1)+1.1*sin(2.*t+.8));
 vec2 head=vec2(sway+1.2*b,-3.15*b+life*(sin(t-.8)+.48*blink))+turn(pos-vec2(579,308),tilt);
 vec2 chest=vec2(.62*sway+b*(.9+.007*(x-490.)),-3.8*b+.45*sway);
 vec2 rest=mix(head,chest,S(308.,409.,y));
 vec2 d=rest;
 vec4 h=lift*wind;vec4 j=drag*wind;vec4 r=trim*wind;
 float C=cloth;
 float bound=1.-S(586.,640.,y);
 // arm supported below the shoulder; the bell sleeve catches air near the cuff
 float arm=S(420.,594.,y)*(1.-S(208.,363.,x));
 float fold=G((x+.53*y-512.)/62.)*S(440.,608.,y);
 vec2 fabric=vec2(-18.*j.z*arm-8.*fold*j.w,-15.*j.w*arm-11.*j.z*fold);
 fabric+=vec2(-8.,-5.)*S(412.,609.,y)*G((x-318.)/48.)*j.z;
 fabric+=vec2(-5.,-3.)*G((x-324.)/47.)*G((y-434.)/59.)*j.w;
 fabric+=vec2(-4.,-5.)*G((x-609.)/48.)*G((y-550.)/58.)*j.z;
 fabric+=vec2(-2.,-1.7)*G((x-537.)/27.)*G((y-430.)/18.)*r.x;
 if(part==0){
  d+=C*fabric;
  float mass=S(606.,730.,x)*S(275.,503.,y);
  d+=mass*turn(pos-vec2(750,320),.083*h.w);
  d.x+=G((y-448.)/103.)*S(662.,777.,x)*11.*h.y;
  d+=S(750.,893.,x)*S(465.,610.,y)*vec2(-18.*h.y,16.*h.z);
  d.x-=G((x-392.)/29.)*G((y-390.)/90.)*6.8*j.x;
  d.x-=G((x-613.)/18.)*G((y-211.)/56.)*1.6*r.z;
  d.y*=mix(bound,1.,S(789.,854.,x)*S(0.,4.,d.y));
 }else if(part==1){
  // Collar lock. Open up the crook and lead the tip past the silk.
  d+=turn(pos-vec2(485,393),.155*j.x)*S(383.,466.,y);
  d+=turn(pos-vec2(523,500),.233*j.y-.067*j.x)*S(475.,554.,y);
  d+=turn(pos-vec2(501,581),.22*h.z-.065*j.y)*S(539.,598.,y);
 }else if(part==2){
  // Three silhouette keys: shoulder arc, open fan, trailing turn.
  float u=clamp((322.-x)/322.,0.,1.);
  float root=S(0.,.38,u);
  float edge=S(359.,514.,y);
  float tail=S(484.,610.,y);
  float high=74.*h.x*u*root+30.*h.y*sin(3.14159*u)*u;
  d.y-=high+edge*(16.*h.y-5.*h.x)+tail*10.*h.z;
  d.x+=(-10.*h.x*sin(3.14159*u)+edge*10.*(h.z-h.y)+tail*(15.*h.z-7.*h.x))*S(0.,50.,x);
  d.x*=S(0.,42.,x);
 }else if(part==3){
  d+=C*fabric;
  float a=.23*r.x;
  float m=.35*r.y+.27*(r.x-r.y);
  d+=C*turn(pos-vec2(366,503),a)*S(498.,546.,y);
  d+=C*(turn(pos-vec2(362,565),m)-turn(pos-vec2(362,565),a))*S(536.,606.,y);
  d.y*=bound;
 }else if(part==4){
  d+=C*fabric;
  float k=S(550.,613.,x);
  d+=C*k*turn(pos-vec2(555,562),.375*r.y);
  d+=C*S(585.,656.,x)*turn(pos-vec2(600,609),.14*r.x-.07*r.y);
  d.y=max(d.y,d.y*bound);
 }else if(part==5){
  float k=(1.-S(155.,292.,x))*S(375.,470.,y);
  d+=k*turn(pos-vec2(285,393),.142*h.w);
  d+=k*S(480.,613.,y)*vec2(-8.*h.z,4.*(h.w-h.z));
  d.y*=bound;
  d.x=min(d.x,d.x*S(0.,48.,x));
 }else if(part==6){
  float k=clamp((y-109.)/150.,0.,1.);
  d+=turn(pos-vec2(480,108),.151*r.z)*S(109.,176.,y);
  d+=turn(pos-vec2(384,165),.244*h.y)*S(148.,233.,y);
 }
 strain=length(d);
 gl_Position=vec4((pos+d)/vec2(512,320)-1.,0.,1.);
}
