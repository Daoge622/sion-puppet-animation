#version 330
uniform float t,wind,life,blink;
uniform int part;
uniform sampler2D guides;
in vec2 pos;
out vec2 uv;
out float strain;
float S(float a,float b,float x){return smoothstep(a,b,x);}
float G(float x){return exp(-x*x);}
float wave(float lag,float phase){
 float u=t-lag;
 return .58*sin(3.*u+phase+.36*sin(t))+.29*sin(5.*u+.5*phase+1.4)+.16*sin(8.*u+phase-1.1)+.07*sin(12.*u+.4);
}
void main(){
 uv=pos/vec2(1024,640);
 float x=pos.x,y=pos.y;
 vec4 g=texture(guides,uv);
 float breath=life*(.79*sin(3.*t-.5+.23*sin(t))+.17*sin(6.*t-.9)+.15*sin(t));
 float tilt=life*(.012*sin(t-.6)+.007*sin(3.*t-1.2)+.003*sin(5.*t)-.003*blink);
 float sway=life*(3.2*sin(t-.1)+1.3*sin(2.*t+.8));
 vec2 head=vec2(sway+1.2*breath,-3.25*breath+life*(1.25*sin(t-.8)+.6*blink))+tilt*vec2(308.-y,x-579.);
 vec2 torso=vec2(.62*sway+breath*(.9+.007*(x-490.)),-3.9*breath+.55*sway);
 vec2 d=mix(head,torso,S(300.,401.,y));
 // Pendulum in the long rear section, weight transferred to its lower lengths
 float right=S(610.,705.,x)*S(305.,490.,y);
 float z=clamp((y-278.)/362.,0.,1.);
 float outer=S(705.,825.,x);
 float tail=wave(.54*z+.17*outer+.0011*(x-740.),.45);
 d+=right*vec2(23.*z*tail,5.*z*wave(.46*z,1.))*wind;
 d+=vec2(9.,-10.)*S(761.,907.,x)*S(481.,590.,y)*wave(.73,1.7)*wind;
 // Swept left locks. Wave fronts propagate along the fan, not screen vertical.
 float l=clamp((418.-x+.22*(y-274.))/477.,0.,1.);
 float sep=S(345.-.49*x,486.-.49*x,y);
 float lower=S(493.-.56*x,612.-.56*x,y);
 float fan=(1.-S(226.,330.,x))* (1.-S(650.-.61*x,688.-.61*x,y));
 fan=max(fan,(1.-S(310.,420.,x))*(1.-S(475.-.43*x,521.-.43*x,y)));
 float waveA=wave(.64*l+.13*sep,-.35);
 float waveB=wave(.58*l+.18*lower,1.28);
 vec2 flow=vec2((9.+9.*lower)*waveB,(31.-9.*lower)*mix(waveA,waveB,.76*sep));
 float protect=1.-S(660.,704.,y+.60*x)*S(78.,142.,x);
 d+=wind*protect*(1.-S(206.,310.,x))*l*vec2(16.*waveB,21.*waveB);
 if(part==2){
  float k=pow(max(0.,1.-x/315.),1.25);
  float lag=.0016*(360.-x)+.00145*(y-315.);
  d+=wind*k*vec2((9.+15.*S(408.,610.,y))*wave(lag,-.1),34.*wave(lag,-.35));
  d.x*=S(0.,60.,x);
 }
 // Wisps at the temple and above the crown
 float wisp;
 wisp=(1.-S(508.,551.,y+.72*x))*(1.-S(326.,513.,x));
 d+=wind*wisp*vec2(-6.,-13.)*wave(.002*(518.-x),.25);
 d.x+=wind*G((x-393.)/32.)*G((y-386.)/94.)*3.8*wave(.24,.5);
 // shoulder and cuff, broadcloth, ribbon tails
 d+=life*vec2(-2.1,-1.5)*G((x-312.)/76.)*G((y-390.)/90.)*sin(3.*t-.95);
 d+=vec2(-5.,-3.)*wind*G((x-222.)/102.)*S(412.,625.,y)*wave(.32,-.7);
 d.x+=wind*S(418.,635.,y)*(g.r*6.*wave(z*.48,-1.)+g.g*8.*wave(z*.57,1.2));
 // lift fringe tips away from eyes
 d.x+=wind*(G((x-613.)/18.)*G((y-211.)/56.)*1.55*wave(.18,.32)+G((x-707.)/40.)*G((y-146.)/44.)*.9*wave(.12,1.));
 if(part==2){d.x*=S(0.,58.,x);}else if(part==1){
  float k=S(393.,608.,y);
  float u=clamp((y-365.)/250.,0.,1.)+.18*S(541.,601.,y)*(1.-S(426.,520.,x));
  d=mix(d,torso,k)+k*vec2(18.*wave(.52*u,.25),-4.7*wave(.56*u,1.35)-6.*(1.-S(431.,521.,x))*wave(.69*u,.3))*wind;
 }else{
  d.y*=1.-S(573.,640.,y);
  d.x*=S(0.,65.,x);
 }
 strain=length(d);
 gl_Position=vec4((pos+d)/vec2(512,320)-1.,0.,1.);
}
