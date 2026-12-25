// Organizador de gaveta, em milímetros.
// Altura, parede (também nas pontas) e fundo em mm. A = 36, 1.4, 1.4. B = 30, 2, 2.
// C = 30, 1.4, 1.4. D = 30, 2, 1.4.
// Para E, use as medidas de D e mude pontas para 1.4.
altura = 30;
parede = 2;
pontas = 2;
fundo = 1.4;
largura = 90;
profundidade = 100;
assert(parede > 0 && altura > fundo && fundo > 0 && pontas > 0 && largura > 2 * parede && profundidade > 2 * pontas);

// Coordenadas do móvel do ensaio. A frente do organizador começa em Y = 8.
translate([-largura/2, 8, 0])
    difference() {
        cube([largura, profundidade, altura]);
        translate([parede, pontas, fundo])
            cube([largura - 2 * parede, profundidade - 2 * pontas, altura]);
    }
