#version 330
uniform float t,life,wind,blink,cloth;
uniform vec4 lift,drag,trim;
uniform int part,shade;
in vec2 pos,bent;
out vec2 uv;
out float strain;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float G(float v){return exp(-v*v);}
vec2 turn(vec2 r,float ang){float c=cos(ang)-1.,s=sin(ang);return mat2(c,s,-s,c)*r;}
void main(){
 float x=pos.x,y=pos.y;
 uv=pos/vec2(1024,640);
 vec4 h=lift*wind;
 vec4 j=drag*wind;
 vec4 r=trim*wind;
 float C=cloth;
 float b=(trim.w-.5)*life;
 float tilt=life*(.009*(lift.z-.5)-.003*blink+.003*sin(t));
 vec2 head=vec2(1.15*life*sin(t),6.3*b+.45*life*blink)+turn(pos-vec2(579,308),tilt);
 vec2 chest=vec2(.9*life*sin(t),5.6*b);
 vec2 d=mix(head,chest,S(306.,399.,y));
 float bound=1.-S(582.,640.,y);
 float cuff=S(412.,596.,y)*(1.-S(218.,366.,x));
 float crease=G((x+.56*y-545.)/48.)*S(414.,577.,y);
 vec2 fabric=vec2((-34.*j.z+8.*wind)*cuff-5.*crease*j.w,(6.*wind-29.*j.w)*cuff-5.*j.z*crease);
 fabric+=vec2(-10.,-8.)*S(410.,604.,y)*G((x-311.)/61.)*(j.z-.28*wind);
 fabric+=vec2(-8.,-3.)*G((x-322.)/61.)*G((y-438.)/54.)*j.w;
 fabric+=vec2(-20.*r.x+5.*wind,21.*r.y-6.*wind)*G((x-625.)/73.)*G((y-519.)/104.);
 fabric+=vec2(-4.,-2.)*G((x-539.)/34.)*G((y-436.)/20.)*r.z;
 if(part==0){
  d+=C*fabric;
  float mass=S(612.,745.,x)*S(286.,494.,y);
  d+=mass*turn(pos-vec2(729,320),.145*(h.w-.48*wind));
  d.x+=G((y-450.)/102.)*S(651.,771.,x)*19.*h.y;
  d+=S(742.,893.,x)*S(473.,615.,y)*vec2(-33.*(j.x-.23*wind),34.*j.y);
  d.x-=G((x-394.)/34.)*G((y-390.)/94.)*8.*(h.z-.4*wind);
  d.x-=G((x-614.)/18.)*G((y-210.)/56.)*2.2*(h.z-.5*wind);
  d.y*=mix(bound,1.,S(775.,848.,x)*S(0.,4.,d.y));
 }else if(part==1){
  d+=bent-pos;
 }else if(part==2){
  float u=clamp((323.-x)/323.,0.,1.);
  float mid=S(0.,.42,u);
  float end=S(338.,509.,y);
  float curl=S(462.,611.,y);
  d.y-=(111.*h.x-13.*wind)*u*mid+(49.*h.y-14.*wind)*sin(3.141593*u)*mid;
  d.y-=end*(34.*h.z-15.*h.x)+curl*10.*j.x;
  d.x+=(-15.*h.x*sin(3.141593*u)+end*15.*(h.z-h.x)+curl*(20.*j.x-9.*h.z))*S(0.,56.,x);
  d.x*=S(0.,50.,x);
 }else if(part==3){
  d+=C*fabric;
  float a=.30*(r.z-.25*wind);
  float m=.35*(r.z-.28*wind)+.18*(j.x-.4*wind);
  d+=C*turn(pos-vec2(367,500),a)*S(493.,555.,y);
  d+=C*(turn(pos-vec2(362,565),m)-turn(pos-vec2(362,565),a))*S(535.,606.,y);
  d.y*=bound;
 }else if(part==4){
  d+=C*fabric;
  d+=C*S(544.,613.,x)*turn(pos-vec2(551,558),.31*j.x);
  d+=C*S(583.,656.,x)*turn(pos-vec2(600,609),.19*r.z-.07*j.x);
  d.y=max(d.y,d.y*bound);
 }else if(part==5){
  float k=(1.-S(118.,294.,x))*S(365.,463.,y);
  d+=k*turn(pos-vec2(285,393),.23*(h.w-.28*wind));
  d+=k*S(460.,610.,y)*vec2(-16.*(j.x-.22*wind),12.*(j.x-h.w));
  d.y*=1.-S(529.,640.,y);
  d.x=min(d.x,d.x*S(0.,48.,x));
 }else if(part==6){
  d+=turn(pos-vec2(480,108),.24*(h.y+.08*wind))*S(109.,176.,y);
  d+=turn(pos-vec2(384,165),.27*(h.x-.28*wind))*S(148.,233.,y);
 }
 if(shade==1)d+=vec2(4.2,5.8)*S(394.,531.,y);
 strain=length(d);
 gl_Position=vec4((pos+d)/vec2(512,320)-1.,0.,1.);
}
