#version 330
in vec2 xy;
in float strain;
uniform sampler2D plate;
uniform vec4 box;
uniform int debug,part;
uniform vec4 eyes[4];
uniform vec2 focus;
uniform vec4 lip;
uniform float smile;
uniform float pitch;
out vec4 outcolor;
float S(float a,float b,float v){float x=clamp((v-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}
vec4 cubic(vec2 p){
 vec2 size=vec2(textureSize(plate,0));
 vec2 q=p*size-.5,i=floor(q),f=q-i;
 vec2 a=f*(-.5+f*(1.-.5*f)),b=1.+f*f*(-2.5+1.5*f),c=f*(.5+f*(2.-1.5*f)),d=f*f*(-.5+.5*f);
 vec2 h=b+c,mid=(i+.5+c/h)/size,lo=(i-.5)/size,hi=(i+2.5)/size;
 return a.y*(a.x*texture(plate,lo)+h.x*texture(plate,vec2(mid.x,lo.y))+d.x*texture(plate,vec2(hi.x,lo.y)))+
 h.y*(a.x*texture(plate,vec2(lo.x,mid.y))+h.x*texture(plate,mid)+d.x*texture(plate,vec2(hi.x,mid.y)))+
 d.y*(a.x*texture(plate,vec2(lo.x,hi.y))+h.x*texture(plate,vec2(mid.x,hi.y))+d.x*texture(plate,hi));
}
void main(){
 vec2 q=xy;
 if(part==0){
  for(int i=0;i<4;i++){
   vec4 g=eyes[i];
   vec2 p=(xy-g.xy)/max(g.zw,vec2(.1));
   float a=max(0.,1.-dot(p,p));
   q-=focus*g.z*a*a;
  }
  if(lip.z>0.){
   vec2 r=(xy-lip.xy)/lip.z;
   float x=cos(lip.w)*r.x+sin(lip.w)*r.y;
   float y=cos(lip.w)*r.y-sin(lip.w)*r.x;
   float a=exp(-(x*x*1.35+y*y*6.));
   vec2 offset=vec2(.085*x,.034-.28*x*x)*smile*lip.z*a;
   q-=mat2(cos(lip.w),sin(lip.w),-sin(lip.w),cos(lip.w))*offset;
  }
 }
 vec2 uv=(q-box.xy)/box.zw;
 // Scale all four premultiplied channels together on a cubic overshoot.
 // Clipping alpha alone would leave a pale one-pixel line across joins.
 vec4 filtered=cubic(uv);
 vec4 col=clamp(filtered/max(1.,filtered.a),0.,1.);
 col.rgb=min(col.rgb,vec3(col.a));
 if(debug==1){
  vec2 cell=abs(fract(xy/pitch+.5)-.5)*pitch;
  float line=1.-S(.18,.8,min(cell.x,cell.y));
  vec3 ink=part==0?mix(vec3(.03,.27,.45),vec3(.21,.97,.87),min(strain/25.,1.)):vec3(1.,.41,.19);
  col.rgb=mix(col.rgb,col.a*ink,.78*line);
 }
 outcolor=col;
}
