#version 330
in vec2 p, rest;
uniform vec2 dim;
out vec2 xy;
out float strain;
void main(){
 xy=rest;
 strain=length(p-rest);
 gl_Position=vec4(p*2./dim-1.,0.,1.);
}
