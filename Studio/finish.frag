#version 330
uniform sampler2D canvas;
out vec4 rgba;
void main(){
 vec4 col=texelFetch(canvas,ivec2(gl_FragCoord.xy),0);
 rgba=vec4(col.rgb/max(col.a,.0001),col.a);
}
