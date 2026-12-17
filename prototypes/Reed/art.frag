#version 330
in vec2 uv;
in float strain;
uniform sampler2D art;
uniform float blink,gaze,smile;
uniform int debug,part,shade;
out vec4 color;
vec4 cubic(vec2 p){
 vec2 size=vec2(1024,640);
 vec2 q=p*size-.5,i=floor(q),f=q-i;
 vec2 a=f*(-.5+f*(1.-.5*f)),b=1.+f*f*(-2.5+1.5*f),c=f*(.5+f*(2.-1.5*f)),d=f*f*(-.5+.5*f);
 vec2 h=b+c,mid=(i+.5+c/h)/size,lo=(i-.5)/size,hi=(i+2.5)/size;
 return a.y*(a.x*texture(art,lo)+h.x*texture(art,vec2(mid.x,lo.y))+d.x*texture(art,vec2(hi.x,lo.y)))+
 h.y*(a.x*texture(art,vec2(lo.x,mid.y))+h.x*texture(art,mid)+d.x*texture(art,vec2(hi.x,mid.y)))+
 d.y*(a.x*texture(art,vec2(lo.x,hi.y))+h.x*texture(art,vec2(mid.x,hi.y))+d.x*texture(art,hi));
}
float S(float a,float b,float x){return smoothstep(a,b,x);}
float G(float x){return exp(-x*x);}
float strand(vec2 r,float a,float b,float h,float width){
 float k=clamp((r.y-201.)/(h-201.),-.35,1.);
 float dx=r.x-mix(a,b,k);
 return (1.-S(-.55,.75,abs(dx)-width*(1.-k)))*(1.-S(h-2.,h,r.y));
}
vec3 lid(vec2 r,vec3 col){
 bool R=r.x>625.;
 float u=R? (r.x-683.)/40.:(557.-r.x)/35.;
 float y=r.y;
 if(abs(u)>1.23||y<194.||y>274.)return col;
 float top=203.+8.*u*u+1.5*u;
 float end=257.-9.*u*u+1.6*u;
 float line=mix(top,end,blink);
 float low=269.-2.*u*u;
 float extent=mix(1.115,.87,S(226.,265.,y));
 float lo=R?mix(642.,658.,S(221.,265.,y)):mix(521.,535.,S(216.,267.,y));
 float hi=R?mix(723.,701.,clamp((y-223.)/43.,0.,1.)):mix(592.,586.,S(217.,254.,y));
 float edge=S(lo-1.6,lo+1.,r.x)*(1.-S(hi-.4,hi+1.6,r.x));
 float area=edge*S(top-7.,top+.5,y)*(1.-S(low-2.,low+2.,y));
 float shade=R?S(661.,710.,r.x+.18*(y-220.)): .48*S(571.,596.,1110.-r.x-.27*(y-210.));
 vec3 skin=mix(vec3(1.,.967,.944),vec3(.767,.54,.49),shade);
 skin-=vec3(.105,.148,.135)*G((y-top)/12.);
 skin-=vec3(.067,.093,.087)*G((y-line+3.)/5.);
 float cover=max(1.-S(line-1.,line+.2,y),S(.79,.99,blink));
 float lash=(1.-S(1.25,2.8,abs(y-line)/((1.08+.28*u)*(1.-.84*S(.59,.98,abs(u))))))*(1.-S(.78,1.08,abs(u)));
 vec3 eyelid=mix(skin,vec3(.20,.116,.16)+.069*u,lash);
 vec3 result=mix(col,eyelid,area*cover*S(0.,.14,blink));
 result=mix(result,eyelid,lash*edge*S(0.,.15,blink));
 float h=0.;
 if(!R){
  h=max(strand(r,530.,536.,250.,5.),strand(r,548.,566.,250.,3.7));
  h=max(h,strand(r,562.,577.,250.,5.9));
  h=max(h,strand(r,570.,582.,235.,1.4));
  h=max(h,strand(r,590.,607.,259.,4.));
 }else{
  h=max(strand(r,668.,670.,241.,1.7),strand(r,678.,684.,246.,3.5));
  h=max(h,strand(r,691.,689.,253.,8.9));
  h=max(h,strand(r,708.,701.,242.,3.));
  h=max(h,strand(r,648.,643.,252.,1.6));
 }
 vec3 hair=mix(vec3(.39,.29,.32),vec3(.62,.49,.48),S(205.,250.,y)) + .055*sin(r.x*1.15+.29*y);
 result=mix(result,hair,h*area*cover*S(0.,.14,blink)*.88);
 vec2 root=vec2(r.x-(R?-.06:.26)*(y-198.),198.);
 vec2 src=mat2(.84805,.52992,-.52992,.84805)*(root-vec2(625,230))+vec2(625,230);
 vec3 sampleHair=texture(art,(src+.5)/vec2(1024,640)).rgb;
 result=mix(result,sampleHair,area*cover*S(0.,.14,blink)*(1.-S(200.,221.,y)));
 result=mix(result,vec3(.19,.12,.15)+.05*u,lash*edge*S(0.,.18,blink)*.82);
 return result;
}
void main(){
 vec2 p=uv*vec2(1024,640)-.5,q=p;
 mat2 rot=mat2(.84805,-.52992,.52992,.84805);
 vec2 r=rot*(p-vec2(625,230))+vec2(625,230);
 if(part==0 && p.x>510. && p.x<740. && p.y<330.){
 float eye=G((r.x-(r.x<625.?562.:681.))/19.)*G((r.y-239.)/17.);
 q-=transpose(rot)*vec2(gaze,.32*gaze)*eye;
 vec2 m=rot*(p-vec2(583,290));
 q-=transpose(rot)*vec2(m.x*.16,-1.7*min(1.,m.x*m.x/49.)+.45)*smile*G(m.x/11.)*G(m.y/5.);
 }
 color=clamp(cubic((q+.5)/vec2(1024,640)),0.,1.);
 if(part==0 && blink>0. && p.x>510. && p.x<740. && p.y<330.)color.rgb=lid(r,color.rgb);
 if(shade==1){float a=color.a*.134*S(404.,515.,p.y);color=vec4(vec3(.28,.075,.164)*a,a);return;}
 if(debug==1){
 vec2 v=abs(fract(p/16.+.5)-.5)*16.;
 color.rgb=mix(color.rgb,(part==1?vec3(1.,.47,.2):mix(vec3(.05,.29,.4),vec3(.12,.94,.96),min(1.,strain/18.)))*color.a,.76*(1.-S(.18,.57,min(v.x,v.y))));
 }
}
