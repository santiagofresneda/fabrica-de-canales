from dirige import *
A=Actor('hf/qbase')
T="A ver, espera. ¿Este tipo se pasó cincuenta años tronándose los dedos de una sola mano? ¿Y la otra? Casi intacta. ¿Y sabes por qué? Porque su mamá le dijo que eso le iba a dar artritis, y el hombre decidió comprobarlo. Después de cincuenta años, ¿qué encontró? Ninguna diferencia aparente entre sus manos. O sea, cincuenta años de investigación científica para poder decirle a su mamá, ¿viste? Ah, por eso."
for sd in [int(sys.argv[1])]:
    if os.path.exists(f'q/j/J_{sd}.wav'):continue
    c=A.cod(T,None,[],sd,temperature=1.0);sf.write(f'q/j/J_{sd}.wav',A.oye([c]),24000);suelta();print('J',sd,flush=True)
