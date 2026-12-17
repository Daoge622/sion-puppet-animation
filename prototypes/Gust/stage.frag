#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D actor;
void main(){
 vec4 a=texture(actor,uv);
 color=vec4(a.rgb/max(a.a,.001),a.a);
}
