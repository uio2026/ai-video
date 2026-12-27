uniform sampler2D frameTex;
out vec4 frag;
vec3 blur(vec2 uv,float l){
    vec2 k=exp2(l)/size*.58;
    return (textureLod(frameTex,uv+k,l).rgb+textureLod(frameTex,uv-k,l).rgb+
            textureLod(frameTex,uv+vec2(-k.x,k.y),l).rgb+textureLod(frameTex,uv+vec2(k.x,-k.y),l).rgb)*.25;
}
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec2 p=uv-.5;
    float l=log2(size.y/1080.);
    vec3 c=textureLod(frameTex,uv,0.).rgb;
    vec3 bloom=.081*blur(uv,2.+l)+.106*blur(uv,4.+l)+.123*blur(uv,5.7+l)+.19*blur(uv,7.+l);
    c=c*.88+bloom*(t<12.5?.38:.69);
    c*=1.-.93*dot(p,p);
    c=max(c-.0012,vec3(0.));
    c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14);
    c=pow(clamp(c,0.,1.),vec3(.45));
    c+=vec3(.014,.024,.035)*(1.-c);
    c+=.013*(hash(gl_FragCoord.xy+t*75.)+hash(gl_FragCoord.yx-t*33.)-1.);
    c*=S(-.04,.69,t)*S(29.84,28.23,t);
    frag=vec4(c,1);
}
