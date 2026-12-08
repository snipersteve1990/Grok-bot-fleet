// =====================================================================
//  Modular DWC Cos Lettuce Pods  -  parametric OpenSCAD source
//  Printer: Bambu Lab P2S (256^3 mm)
//  Filament: matte black PETG, epoxy-sealed inside.  Units: mm.
//
//  Export any part from the command line, e.g.
//    openscad -D 'part="pod_straight"' -o pod_straight.stl hydro_pods.scad
//  Parts: pod_straight, pod_corner, pod_return, lid, lid_inlet,
//         nursery_lid, nursery_lid_inlet, connector, blank_cap,
//         standpipe, drain_elbow, foot, key, port_test_coupon, assembly
// =====================================================================

part = "assembly";

/* ---------- main dimensions ---------- */
pod_w        = 200;   // outside footprint (square)
pod_h        = 210;   // outside height
wall         = 3;     // side wall
floor_t      = 4;     // floor
corner_r     = 10;    // outside corner radius
water_level  = 180;   // overflow level, measured from pod base
port_z       = 120;   // port centre height from pod base

/* ---------- ports / O-rings ---------- */
// O-ring: 20 mm ID x 3 mm CS (NBR70 or EPDM).  Bore 25.4, spigot 25.0,
// groove root 20.6 x 4.0 wide  ->  ~20% squeeze, ~3% stretch, ~74% fill.
bore_d       = 25.4;  // port / socket bore (tune +/-0.2 after test coupon)
spigot_d     = 25.0;  // connector / plug OD
groove_d     = 20.6;  // O-ring groove root diameter
groove_w     = 4.0;   // O-ring groove width
flow_d       = 16;    // bore through connectors, standpipe, elbow
bore_len     = 15;    // bore depth from outside face (wall + boss)
lip_d        = 20;    // stop lip inside each port bore
boss_d       = 40;    // port boss OD (inside the pod)

/* ---------- lid ---------- */
lid_t        = 3;     // lid plate
lid_plug_h   = 8;     // locating/light-trap skirt that drops inside the pod
lid_clear    = 0.4;   // per side
netpot_hole  = 76;    // 3" (75 mm) net pot
nursery_hole = 51;    // 50 mm wick/net cups (55 mm lip), 3 per nursery lid
inlet_hole   = 16;    // pump inlet tube hole (for 13 mm / 1/2" poly)
inlet_pos    = [-68, 68];

/* ---------- joining keys (dovetail) ---------- */
rib_off      = 70;    // ribs at +/-70 mm along every wall
rib_w        = 16;
rib_t        = 6;     // rib depth inside the wall
dt_face      = 10;    // dovetail width at the pod face
dt_inner     = 14;    // dovetail width at depth
dt_depth     = 4;
dt_len       = 60;    // slot length down from rim
key_clear    = 0.25;

/* ---------- feet (coarse printed thread) ---------- */
foot_pos     = 80;    // foot sockets at (+/-80, +/-80)
foot_boss_d  = 34;
foot_thr_r   = 10.5;  // male thread: circle r, eccentric e, pitch p
foot_thr_e   = 1.0;
foot_thr_p   = 4;
foot_thr_len = 18;
foot_col_h   = 35;    // fixed column -> ~43-58 mm clearance under pods
thread_clear = 0.3;

/* ---------- return pod drain ---------- */
drain_pos    = [50, 50];
drain_boss_d = 40;
drain_thr_r  = 13.7;  drain_thr_e = 1.0;  drain_thr_p = 5;
hose_id      = 19;    // 19 mm (3/4") ID return hose

$fn = 72;
eps = 0.01;

/* =================== helpers =================== */
module rsq(s, r, h) linear_extrude(h) offset(r=r) square(s-2*r, center=true);
module xcyl(d, h) rotate([0,90,0]) cylinder(d=d, h=h);
// eccentric-circle twist thread: robust, prints well vertically
module ethread(r, e, p, h)
  linear_extrude(height=h, twist=-360*h/p, slices=max(8,ceil(h/p*32)), convexity=6)
    translate([e,0]) circle(r=r, $fn=48);
function wall_angle(w) = w=="E"?0 : w=="N"?90 : w=="W"?180 : 270;

/* =================== pod body =================== */
module port_solid() {
  x0 = pod_w/2 - bore_len - 2;      // boss inner end
  hull() {
    translate([x0,0,port_z]) xcyl(boss_d, pod_w/2 - x0 - wall/2);
    translate([pod_w/2-wall-1, -boss_d/2, port_z-boss_d/2-16]) cube([1,boss_d,1]);
  }
}
module port_void() {
  translate([pod_w/2-bore_len,0,port_z]) xcyl(bore_d, bore_len+5);
  translate([pod_w/2-1,0,port_z]) rotate([0,90,0]) cylinder(d1=bore_d, d2=bore_d+2, h=1+eps);
  translate([pod_w/2-bore_len-3,0,port_z]) xcyl(lip_d, 5);
}
rib_len = dt_len + 15;   // ribs only where the dovetail slots are, 45-degree underside
module ribs() for (s=[-1,1]) hull() {
  translate([pod_w/2-wall-rib_t, s*rib_off-rib_w/2, pod_h-rib_len]) cube([rib_t+1, rib_w, rib_len]);
  translate([pod_w/2-wall-0.5, s*rib_off-rib_w/2, pod_h-rib_len-rib_t]) cube([0.5, rib_w, 1]);
}
module dt_slot() for (s=[-1,1])
  translate([0, s*rib_off, pod_h-dt_len]) linear_extrude(dt_len+1)
    polygon([[pod_w/2+1, -dt_face/2], [pod_w/2, -dt_face/2], [pod_w/2-dt_depth, -dt_inner/2],
             [pod_w/2-dt_depth, dt_inner/2], [pod_w/2, dt_face/2], [pod_w/2+1, dt_face/2]]);
module foot_bosses() for (x=[-1,1], y=[-1,1])
  hull() {
    translate([x*foot_pos, y*foot_pos, 0]) cylinder(d=foot_boss_d, h=floor_t+20);
    translate([x*(pod_w/2-wall-1), y*(pod_w/2-wall-1), 0]) cylinder(d=2, h=floor_t+20);
  }
module foot_sockets() for (x=[-1,1], y=[-1,1])
  translate([x*foot_pos, y*foot_pos, -eps]) ethread(foot_thr_r+thread_clear, foot_thr_e, foot_thr_p, foot_thr_len+eps);

// floor socket (return pod): thread 0-14, elbow bore 14-27, lip 27-29, standpipe bore 29-44
drain_lip_top = 29;  drain_boss_h = 44;
module drain_boss() translate([drain_pos[0], drain_pos[1], 0]) cylinder(d=drain_boss_d, h=drain_boss_h);
module drain_void() translate([drain_pos[0], drain_pos[1], 0]) {
  translate([0,0,-eps]) ethread(drain_thr_r+thread_clear, drain_thr_e, drain_thr_p, 14+eps);
  translate([0,0,14-eps]) cylinder(d=bore_d, h=13+eps);
  translate([0,0,26]) cylinder(d=18, h=4);
  translate([0,0,drain_lip_top]) cylinder(d=bore_d, h=drain_boss_h-drain_lip_top+1);
  translate([0,0,drain_boss_h-1]) cylinder(d1=bore_d, d2=bore_d+2, h=1+eps);
}

module pod_body(ports=["W","E"], drain=false) {
  difference() {
    intersection() {
      union() {
        difference() {
          rsq(pod_w, corner_r, pod_h);
          translate([0,0,floor_t]) rsq(pod_w-2*wall, corner_r-wall, pod_h);
        }
        for (a=[0,90,180,270]) rotate([0,0,a]) ribs();
        foot_bosses();
        for (p=ports) rotate([0,0,wall_angle(p)]) port_solid();
        if (drain) drain_boss();
      }
      rsq(pod_w, corner_r, pod_h);
    }
    for (p=ports) rotate([0,0,wall_angle(p)]) port_void();
    for (a=[0,90,180,270]) rotate([0,0,a]) dt_slot();
    foot_sockets();
    if (drain) drain_void();
  }
}

/* =================== lids =================== */
module lid(holes=[[0,0]], hole_d=netpot_hole, inlet=false) {
  plug = pod_w - 2*wall - 2*lid_clear;
  difference() {
    union() {
      rsq(pod_w, corner_r, lid_t);
      translate([0,0,-lid_plug_h]) difference() {      // skirt (prints upside-down: plate on bed)
        rsq(plug, corner_r-wall, lid_plug_h+eps);
        translate([0,0,-1]) rsq(plug-4.8, corner_r-wall-2.4, lid_plug_h+2);
      }
    }
    for (h=holes) translate([h[0],h[1],-lid_plug_h-1]) cylinder(d=hole_d, h=lid_plug_h+lid_t+2);
    if (inlet) translate([inlet_pos[0],inlet_pos[1],-lid_plug_h-1]) cylinder(d=inlet_hole, h=lid_plug_h+lid_t+2);
    for (a=[0,90,180,270], s=[-1,1]) rotate([0,0,a])        // clear the ribs
      translate([pod_w/2-wall-rib_t-1.5, s*rib_off-rib_w/2-0.5, -lid_plug_h-1]) cube([rib_t+5, rib_w+1, lid_plug_h+1]);
  }
}
nursery_pos = [[0,45],[-50,-35],[50,-35]];

/* =================== small parts =================== */
module oring_spigot(len, grooves) difference() {
  union() {
    cylinder(d=spigot_d-2, h=1);  translate([0,0,1]) cylinder(d=spigot_d, h=len-2);
    translate([0,0,len-1]) cylinder(d1=spigot_d, d2=spigot_d-2, h=1);
    translate([0,0,0]) cylinder(d1=spigot_d-2, d2=spigot_d, h=1);
  }
  for (g=grooves) translate([0,0,g-groove_w/2]) difference() {
    cylinder(d=spigot_d+1, h=groove_w);  translate([0,0,-1]) cylinder(d=groove_d, h=groove_w+2);
  }
}
module connector() { L = 2*bore_len - 0.6;
  difference() { oring_spigot(L, [7, L-7]); translate([0,0,-1]) cylinder(d=flow_d, h=L+2); } }

module blank_cap() {               // flange on the bed, plug up; knurled rim to twist-pull
  cylinder(d=40, h=5, $fn=30);
  translate([0,0,5-eps]) oring_spigot(13, [6.5]);
}

module standpipe() { L = water_level - drain_lip_top;
  difference() {
    union() {
      oring_spigot(15, [7.5]);
      translate([0,0,14]) cylinder(d=spigot_d, h=L-14);
      translate([0,0,drain_boss_h-drain_lip_top+3]) cylinder(d=32, h=4);   // lift grip ring
    }
    translate([0,0,-1]) cylinder(d=flow_d, h=L+2);
    for (a=[0:60:359]) rotate([0,0,a]) translate([0,-1.5,L-4]) cube([20,3,5]);  // crown notches
  }
}

module barb(len=28) {             // for 19 mm ID hose, along +X
  rotate([0,90,0]) difference() {
    union() { cylinder(d=hose_id-1, h=len);
      for (i=[0:2]) translate([0,0,6+i*7]) cylinder(d1=hose_id+2.5, d2=hose_id-1, h=7); }
    translate([0,0,-1]) cylinder(d=flow_d-2, h=len+2);
  }
}
module drain_elbow() {            // z=0 seats against pod underside
  blk = 34; bz = -33; cz = -19;
  difference() {
    union() {
      ethread(drain_thr_r, drain_thr_e, drain_thr_p, 13);
      translate([0,0,13-eps]) oring_spigot(13, [6.5]);
      translate([0,0,-5]) cylinder(d=46, h=5, $fn=8);
      translate([-blk/2,-blk/2,bz]) cube([blk,blk,bz*-1-5+eps]);
      translate([blk/2-1,0,cz]) barb();
    }
    translate([0,0,cz]) cylinder(d=flow_d, h=60);
    translate([0,0,cz]) sphere(d=flow_d);
    translate([0,0,cz]) xcyl(flow_d, blk/2+1);
  }
}

module foot() { pad=8;
  difference() { cylinder(d=38, h=pad, $fn=24); }                // 24 flats = grip
  translate([0,0,pad-eps]) cylinder(d=28, h=foot_col_h-pad);
  translate([0,0,foot_col_h-eps]) ethread(foot_thr_r, foot_thr_e, foot_thr_p, foot_thr_len);
}

module key() { c = key_clear; h = dt_len - 2;
  linear_extrude(h) polygon([
    [-dt_depth+c, -dt_inner/2+c], [0, -dt_face/2+c], [dt_depth-c, -dt_inner/2+c],
    [dt_depth-c,  dt_inner/2-c],  [0,  dt_face/2-c], [-dt_depth+c,  dt_inner/2-c]]);
}

// small wall section with one port: print 2 + a connector to check O-ring fit before the big prints
module port_test_coupon() {
  intersection() {
    translate([0,0,-port_z+25]) pod_body(ports=["E"]);
    translate([pod_w/2-25, -30, 0]) cube([25, 60, 50]);
  }
}

/* =================== part selector =================== */
module show(p) {
  if (p=="pod_straight")      pod_body(["W","E"]);
  else if (p=="pod_corner")   pod_body(["W","S"]);
  else if (p=="pod_return")   pod_body(["W"], drain=true);
  else if (p=="lid")          translate([0,0,lid_t]) rotate([180,0,0]) lid();
  else if (p=="lid_inlet")    translate([0,0,lid_t]) rotate([180,0,0]) lid(inlet=true);
  else if (p=="nursery_lid")  translate([0,0,lid_t]) rotate([180,0,0]) lid(nursery_pos, nursery_hole);
  else if (p=="nursery_lid_inlet") translate([0,0,lid_t]) rotate([180,0,0]) lid(nursery_pos, nursery_hole, true);
  else if (p=="connector")    connector();
  else if (p=="blank_cap")    blank_cap();
  else if (p=="standpipe")    standpipe();
  else if (p=="drain_elbow")  translate([0,0,33]) drain_elbow();
  else if (p=="foot")         foot();
  else if (p=="key")          key();   // print standing up, no overhangs
  else if (p=="port_test_coupon") port_test_coupon();
  else if (p=="assembly")     assembly();
  else if (p=="assembly_open") assembly(false);
  else if (p=="small_parts") {  // preview layout of the small parts
      color("grey") translate([-120,0,0]) connector();
      color("orange") translate([-75,0,0]) blank_cap();
      color("lightblue") translate([-25,0,0]) standpipe();
      color("tan") translate([30,0,33]) drain_elbow();
      color("dimgrey") translate([110,0,0]) foot();
      color("silver") translate([160,0,0]) key();
      color("teal") translate([185,-30,0]) port_test_coupon(); }
  else if (p=="return_cutaway") difference() {   // preview only: return pod + standpipe + elbow, front cut away
      union() { pod_body(["W"], true);
        color("lightblue") translate([drain_pos[0],drain_pos[1],drain_lip_top]) standpipe();
        color("orange") translate([drain_pos[0],drain_pos[1],0]) rotate([0,0,0]) drain_elbow();
        color("grey") translate([-pod_w/2-14.7,0,port_z]) rotate([0,90,0]) connector(); }
      translate([-150,-300+drain_pos[1],-60]) cube([300,300,300]); }
}

// 2 x 4 grid, water snakes 1>2>3>4 (row 1) then 5>6>7>8 (row 2) to the standpipe
module assembly(lids=true) {
  P = pod_w;  y1 = P/2;  y2 = -P/2;
  layout = [ // [x, y, type, rot]
    [-1.5*P, y1, "s", 0], [-0.5*P, y1, "s", 0], [0.5*P, y1, "s", 0], [1.5*P, y1, "c", 0],
    [ 1.5*P, y2, "c", -90], [0.5*P, y2, "s", 0], [-0.5*P, y2, "s", 0], [-1.5*P, y2, "r", 180]];
  for (i=[0:7]) let(L=layout[i]) translate([L[0], L[1], 45]) rotate([0,0,L[3]]) {
    color(i==7 ? [0.25,0.25,0.3] : [0.18,0.18,0.18])
      if (L[2]=="s") pod_body(["W","E"]); else if (L[2]=="c") pod_body(["W","S"]); else pod_body(["W"], true);
    if (lids) color([0.3,0.3,0.3]) translate([0,0,pod_h])
      if (i==0) lid(inlet=true); else lid();
    if (lids) color("green") translate([0,0,pod_h+lid_t]) cylinder(d1=30, d2=170, h=120, $fn=24); // lettuce
    for (x=[-1,1], y=[-1,1]) color([0.1,0.1,0.1]) translate([x*foot_pos, y*foot_pos, -45]) foot();
    if (L[2]=="r") color("lightblue") translate([drain_pos[0], drain_pos[1], drain_lip_top]) standpipe();
  }
  color("orange") translate([-2*P-4,y1,45+port_z]) rotate([0,-90,0]) cylinder(d=34,h=3); // blank cap on pod 1
}

show(part);
