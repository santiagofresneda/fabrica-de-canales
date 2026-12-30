// Studio 2.0 · Luces. h=HDRI (Poly Haven, CC0), k=principal [color,int,x,y,z], b=contornos [[color,int,x,y,z]..], r=relleno [cielo,suelo,int], e=entorno, x=exposición, g=color grading
export const LUZ2={
 manana:{h:'apartment',k:[0xffdfae,120,-3.4,4.2,3.6],b:[[0xfff0d0,2.6,-3,3,-3],[0xbfe0ff,1.5,4,2,-2]],r:[0xdcecff,0x8a5a34,.75],e:.42,x:1.0,g:'calido'},
 mediodia:{h:'park',k:[0xfff4df,128,-2.4,5.4,3.8],b:[[0xffffff,2.6,3,3,-3],[0xcfe6ff,1.6,-4,2,-2]],r:[0xcfe6ff,0x7a8a4a,.95],e:.5,x:1.0,g:'vivo'},
 atardecer:{h:'sunset',k:[0xffb36a,125,-4,2.8,3],b:[[0xff7a4a,3,4,2,-3],[0x8a7aff,1.6,-4,3,-2]],r:[0xffc9a0,0x5a3050,.55],e:.45,x:1.0,g:'calido'},
 noche:{h:'night',k:[0xffcf96,80,-2.6,3.6,4],b:[[0x5c8cff,3.6,3,3,-3],[0x7aa0ff,2.2,-4,2.4,-2]],r:[0x4a66b0,0x2a2038,.7],e:.35,x:1.05,g:'frio'},
 interior:{h:'lobby',k:[0xffe2bd,112,-2.8,4.2,4.2],b:[[0xffd9e2,2.4,3.4,3,-3],[0xfff0d8,1.7,-4,2,-2]],r:[0xfff0e6,0x9a6a58,.8],e:.42,x:1.0,g:'calido'},
 interiorFrio:{h:'studio',k:[0xf2f7ff,112,-2.6,4.2,4.2],b:[[0xcfe6ff,2.6,3.4,3,-3],[0xffffff,1.6,-4,2,-2]],r:[0xe4f2ff,0x8a98a0,.8],e:.45,x:1.0,g:'limpio'},
 laboratorio:{h:'lab',k:[0xf6fbff,112,-2.4,4.6,4.0],b:[[0x7fe6e0,2.8,3.6,2.6,-3],[0xffffff,1.7,-4,2,-2]],r:[0xe0f4f6,0x78909a,.85],e:.45,x:1.0,g:'limpio'},
 hospital:{h:'studio',k:[0xffffff,110,-2.2,4.8,4],b:[[0xbfe8ff,2.4,3.6,2.6,-3],[0xffffff,1.7,-4,2,-2]],r:[0xeaf6ff,0x90a4ac,.95],e:.5,x:1.02,g:'limpio'},
 misterio:{h:'night',k:[0xbcd0ff,60,-3.6,3.4,2.0],b:[[0x5a6cff,4,3,3,-3],[0x35c0c8,2.4,-3.6,2,-2.4]],r:[0x3a4a88,0x1a1428,.45],e:.25,x:1.05,g:'frio'},
 dramatica:{h:'warehouse',k:[0xffc27a,110,-4.2,2.6,2.2],b:[[0xff5a3a,3.4,3.4,2.4,-3],[0x6a7aff,2,-4,3,-2]],r:[0x6a4a5a,0x1a1018,.35],e:.28,x:1.0,g:'contraste'},
 comica:{h:'studio',k:[0xfff0d8,125,-2,4.6,4.4],b:[[0xffe08a,2.8,3.4,3,-3],[0xff9ac0,1.8,-4,2,-2]],r:[0xfff0ff,0xb08a70,1],e:.5,x:1.02,g:'vivo'},
 frio:{h:'dawn',k:[0xc4e0ff,84,-2.6,4.2,4.0],b:[[0x7fc8ff,4,3.4,3,-3],[0xa8d8ff,2.6,-4,2,-2]],r:[0x9cc8ff,0x3a5a90,.8],e:.38,x:.95,g:'hielo'},
 cuerpo:{h:'sunset',k:[0xffc4b4,78,-2.2,3.8,3.6],b:[[0xff4a6a,4.4,3.2,2.4,-3],[0xff9a5a,2.8,-3.6,2,-2]],r:[0xffa0a8,0x701c34,.95],e:.4,x:1.02,g:'contraste'},
 descubrimiento:{h:'studio',k:[0xfff2d8,125,-2.4,4.8,4.2],b:[[0xffd27a,3.2,3.2,3.4,-3],[0x9ad8ff,2.2,-4,2.4,-2]],r:[0xffffff,0x7a7a8a,.85],e:.5,x:1.02,g:'vivo'},
 tormenta:{h:'night',k:[0xb8c8e8,78,-3,4.4,3],b:[[0x8ab0ff,3.6,3.4,3,-3],[0x8a9ac8,2,-4,2,-2]],r:[0x6a7aa0,0x2a2c38,.7],e:.3,x:1,g:'frio'}};
