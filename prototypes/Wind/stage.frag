#version 330
in vec2 uv;
uniform sampler2D actor,garden,dust;
uniform float t;
uniform int mode;
out vec4 color;
void main(){
 vec2 p=uv;
 if(mode==1){
  vec4 a=p.x>=1.?vec4(0.):texture(actor,p);
  color=vec4(a.rgb/max(a.a,.001),a.a);
  return;
 }
 if(mode==0||mode==3)p=(uv-.5)*(.983+.011*cos(t))+.5+vec2(.004*sin(t),.002*sin(2.*t));
 if(mode==3)p.x*=1.11111111;
 vec4 a=p.x>=1.?vec4(0.):texture(actor,p);
 vec3 bg=texture(garden,(uv-.5)*.964+.5+vec2(.013*sin(t),.009*cos(t))).rgb;
 float phase=fract(t/6.2831853);
 vec2 q=uv*vec2(mode==3?1.11111:1.,1.)+vec2(.009*sin(2.*t+uv.y*4.),.018*sin(t+uv.x*4.));
 vec2 light=vec2(0.);
 for(int i=0;i<3;i++){
  float f=fract(phase+float(i)/3.);
  vec2 a=q+vec2(float(i)*.314+.31*f,.37*float(i)+f*.09);
  light+=texture(dust,a).rg*pow(sin(3.14159265*f),2.)*.84;
 }
 bg+=vec3(1.,.94,.79)*light.r;
 if(mode==2)bg=mix(vec3(.065,.096,.17),vec3(.98,.966,.93),step(.5,uv.x));
 vec3 c=bg*(1.-a.a)+a.rgb;
 if(mode==0||mode==3){
  vec2 v=(uv-vec2(.248,.406))*vec2(1.6,1.);
  c+=vec3(1.,.76,.65)*(.12+.035*sin(t*2.))*exp(-9.*dot(v,v))*(1.-c);
  c+=vec3(1.,.92,.8)*light.g*(1.-.94*a.a);
  c+=.0028*(fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))-.5);
 }
 color=vec4(c,1.);
}

