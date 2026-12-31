#version 140
// Recorta a janela num respingo que cresce; a beira é tinta pura.
#include "colormanagement.glsl"

uniform sampler2D sampler;
uniform vec4 modulation;
uniform int textureWidth;
uniform int textureHeight;
uniform float animationProgress;    // 0 = fechado, 1 = janela inteira
uniform vec4 tinta;
uniform float bolha;                // 1 = bolha (ao fechar), 0 = respingo (ao abrir)

in vec2 texcoord0;
out vec4 fragColor;

void main()
{
    vec4 tex = sourceEncodingToNitsInDestinationColorspace(texture(sampler, texcoord0)) * modulation;
    vec2 tam = vec2(float(textureWidth), float(textureHeight));
    vec2 p = (texcoord0 - 0.5) * tam;
    float ang = atan(p.y, p.x), dist = length(p), alcance = length(tam) * 0.5;
    float bracos = pow(0.5 + 0.5 * sin(ang * 9.0 + 1.3 + 0.8 * sin(ang * 2.0)), 3.0) * (0.55 + 0.45 * sin(ang * 4.0 + 0.7));
    float onda = mix(bracos * 0.52, 0.035 * sin(ang * 3.0 + animationProgress * 9.0), bolha);
    float raio = alcance * animationProgress * mix(1.12, 1.03, bolha) * (1.0 + onda * (1.0 - animationProgress * 0.6));
    float beira = mix(0.17, 0.05, bolha) * alcance * (1.0 - smoothstep(0.55, 1.0, animationProgress)) + 0.5;
    float dentro = 1.0 - smoothstep(raio - 1.5, raio, dist);
    float molhado = smoothstep(raio - beira - 2.0, raio - beira, dist);
    vec4 cor = encodingToNits(vec4(tinta.rgb, 1.0), gamma22_EOTF, 0.0, destinationReferenceLuminance) * tex.a;
    fragColor = nitsToDestinationEncoding(mix(tex, cor, molhado) * dentro);
}
