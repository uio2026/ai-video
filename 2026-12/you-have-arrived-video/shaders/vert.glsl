#version 430
// One vertex shader for everything: a rigid part, or a part bent along a curve (coats, sleeves, legs, tails).
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col; in vec2 in_ik; in vec3 in_rest;
uniform mat4 VP; uniform vec4 U[10];
out vec3 vN, vC, vW, vR; flat out float vI; flat out float vK; flat out float vG;
void main(){
  vec3 p = in_pos, n = in_nrm;
  if (U[4].y > .5) {                                   // bend: y in 0..1 runs along a Bezier curve
    float t = p.y, a = 1. - t, h = clamp(t, 0., 1.), b = 1. - h;
    vec3 A = U[5].xyz, B = U[6].xyz, C = U[7].xyz, D = U[8].xyz;
    vec3 T = normalize(3.*b*b*(B-A) + 6.*b*h*(C-B) + 3.*h*h*(D-C) + 1e-6);
    vec3 q = b*b*b*A + 3.*b*b*h*B + 3.*b*h*h*C + h*h*h*D + T*(t-h);
    float r = b*b*b*U[5].w + 3.*b*b*h*U[6].w + 3.*b*h*h*U[7].w + h*h*h*U[8].w;
    float cw = cos(U[9].w*h), sw = sin(U[9].w*h);
    vec3 X = normalize(U[9].xyz - T*dot(U[9].xyz, T)), Z = cross(X, T); vec3 X2 = X*cw + Z*sw; Z = cross(X2, T); X = X2;
    p = q + (X*p.x + Z*p.z)*r; n = normalize(X*n.x + T*n.y*.4 + Z*n.z);
  }
  mat4 M = transpose(mat4(U[0], U[1], U[2], vec4(0,0,0,1)));
  vec4 w = M*vec4(p,1); vW = w.xyz; vN = transpose(inverse(mat3(M)))*n; vC = in_col*U[3].rgb; vR = in_rest;
  vI = in_ik.x + U[4].x; vK = U[4].z >= 0. ? U[4].z : in_ik.y; vG = U[4].w;
  gl_Position = VP*w;
}
