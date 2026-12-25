// Suporte de demonstração. Dimensões em milímetros.
include <BOSL2/std.scad>
largura = 100;
profundidade = 42;
base = 8;
eixo = 24;
altura_centro = 34;
parede = 6;
furo = 6;
raio = eixo/2 + parede;
$fn = 96;
assert(eixo>0 && furo>0 && parede>2 && base>4);
assert(altura_centro > base + raio);
assert(largura/2 > raio+2*furo+6 && profundidade >= 36);

difference() {
    union(){
        translate([0,0,base/2]) cuboid([largura,profundidade,base],rounding=2);
        hull(){
            translate([0,0,base]) cuboid([2*raio+10,16,2], rounding=0.8);
            translate([0,0,altura_centro]) rotate([90,0,0])
                cylinder(h=16, r=raio-1, center=true);
        }
        translate([0,0,altura_centro]) rotate([90,0,0]) cyl(h=28, r=raio, chamfer=1.2);
        for (s=[-1,1]) hull(){
            translate([s*(raio+12),0,base]) cuboid([3,6,2], rounding=0.7);
            translate([s*(raio-2),0,altura_centro]) cuboid([2,6,4], rounding=0.7);
        }
    }
    translate([0,0,altura_centro]) rotate([90,0,0])
        cylinder(h=40, d=eixo, center=true);
    for (s=[-1,1]) translate([0,15*s,altura_centro]) rotate([90,0,0])
        cylinder(h=5,d=eixo+4,center=true);
    for(x=[-1,1],y=[-1,1]) translate([x*(largura/2-11), y*(profundidade/2-10),-1]){
        cylinder(h=base+2,d=furo);
        translate([0,0,base-2]) cylinder(h=5,d=furo+5);
    }
}
