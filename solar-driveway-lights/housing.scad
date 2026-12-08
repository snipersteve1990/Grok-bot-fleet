// Driveway solar bollard — concept CAD
// Units: millimetres. ASA post-top housing on a 1.5 m star picket (waratah / Y-post).
// Colour() only works in OpenSCAD preview (F5 / --preview), not CGAL render.

// ----- overall dimensions -----
pick_len   = 1500;          // star picket length
embed      = 500;           // driven into ground
agl        = pick_len - embed; // 1000 mm above ground

body_od    = 80;
wall       = 3.2;
batt_h     = 85;            // 32700 cell 70 mm + foam + protection board
elec_h     = 55;
diff_h     = 45;
cap_h      = 18;
body_h     = batt_h + elec_h + diff_h + cap_h; // 203 mm

house_z    = agl - 25;      // 975 mm AGL: 25 mm of picket socketed in the base
diff_z     = house_z + batt_h + elec_h;        // 1115 mm AGL

panel_w    = 200;           // east-west
panel_l    = 250;           // north-south, typical 5–6 W 12 V class
panel_t    = 8;
panel_tilt = 55;            // degrees from horizontal, facing +Y = North

saddle_z   = house_z - 70;
saddle_h   = 36;

$fn = 72;

view = is_undef(VIEW) ? "beauty" : VIEW;

module star_profile(arm=36, t=4) {
    for (a = [0, 120, 240])
        rotate([0, 0, a])
            translate([-t/2, -t/2])
                square([t, arm]);
}

module star_picket() {
    color([0.66, 0.68, 0.64]) {
        translate([0, 0, -embed + 40])
            linear_extrude(height=pick_len - 40)
                star_profile();
        // pointed tip
        translate([0, 0, -embed])
            linear_extrude(height=40, scale=0.15)
                star_profile();
    }
}

module ground_cutaway() {
    // soil block with a quarter cut away so the embedment is visible
    difference() {
        union() {
            color([0.42, 0.30, 0.18])
                translate([0, 0, -embed])
                    cylinder(h=embed - 3, d=360, $fn=80);
            color([0.30, 0.40, 0.20])
                translate([0, 0, -3])
                    cylinder(h=5, d=380, $fn=80);
        }
        // keep the picket visible
        translate([0, 0, -embed - 2])
            cylinder(h=embed + 10, d=20);
        // quarter cutaway toward the camera ( +X, -Y )
        color([0.42, 0.30, 0.18])
            translate([0, 0, -embed - 4])
                rotate([0, 0, -90])
                    cube([200, 200, embed + 12]);
    }
}

module body_shell(h, od=body_od, id=body_od - 2*wall) {
    difference() {
        cylinder(h=h, d=od);
        translate([0, 0, wall])
            cylinder(h=h + 1, d=id);
    }
}

module battery_cup() {
    color([0.07, 0.07, 0.08])
    difference() {
        body_shell(batt_h);
        translate([0, 0, -1])
            linear_extrude(height=30)
                offset(delta=1.4)
                    star_profile();
    }
    // foam liner
    color([0.16, 0.14, 0.12])
        translate([0, 0, wall + 2])
            difference() {
                cylinder(h=batt_h - wall - 10, d=body_od - 2*wall - 0.8);
                cylinder(h=batt_h, d=44);
            }
    // 32700 cell, standing (32.2 x 70 mm)
    color([0.10, 0.22, 0.12])
        translate([0, 0, wall + 8])
            cylinder(h=70, d=32.2);
    color([0.2, 0.2, 0.2])
        translate([0, 0, wall + 8 + 70])
            cylinder(h=2, d=30);
}

module electronics_can() {
    color([0.07, 0.07, 0.08])
    difference() {
        body_shell(elec_h);
        // PG7 gland hole, south
        rotate([90, 0, 180])
            translate([0, elec_h/2, 0])
                cylinder(h=50, d=12.5);
        // M12 vent, east
        rotate([90, 0, 90])
            translate([0, elec_h/2, 0])
                cylinder(h=50, d=12);
    }
    // PG7 gland
    color([0.12, 0.12, 0.12])
    rotate([90, 0, 180])
        translate([0, elec_h/2, body_od/2 - 2]) {
            cylinder(h=10, d=17, $fn=6);
            cylinder(h=16, d=12);
        }
    // vent plug
    color([0.18, 0.18, 0.19])
    rotate([90, 0, 90])
        translate([0, elec_h/2, body_od/2 - 2])
            cylinder(h=8, d=16, $fn=16);
    // dummy boards (inside, visible through diffuser from above if cut)
    color([0.15, 0.38, 0.18])
        translate([-18, -14, 8])
            cube([36, 28, 2]);
    color([0.10, 0.12, 0.22])
        translate([-12, -10, 12])
            cube([23, 18, 4]);
}

module pixels() {
    for (a = [0, 120, 240])
        rotate([0, 0, a])
            translate([0, 21, diff_h/2])
                color([0.95, 0.95, 1.0])
                    cube([5, 5, 1.6], center=true);
}

module diffuser() {
    // opaque-enough teal so it reads as a glowing ring in preview
    color([0.20, 0.92, 0.85, 0.82])
    difference() {
        cylinder(h=diff_h, d=body_od + 6);
        translate([0, 0, -1])
            cylinder(h=diff_h + 2, d=body_od - 3);
        for (a = [10:30:350])
            rotate([0, 0, a])
                translate([body_od/2 - 1, -5.5, 5])
                    cube([10, 11, diff_h - 10]);
    }
    color([0.07, 0.07, 0.08]) {
        difference() {
            cylinder(h=3.5, d=body_od + 6);
            translate([0, 0, -1]) cylinder(h=6, d=body_od - 6);
        }
        translate([0, 0, diff_h - 3])
            difference() {
                cylinder(h=3, d=body_od + 6);
                translate([0, 0, -1]) cylinder(h=6, d=body_od - 6);
            }
    }
    pixels();
}

module top_cap() {
    color([0.07, 0.07, 0.08])
    difference() {
        union() {
            cylinder(h=cap_h, d=body_od + 6);
            translate([0, 0, cap_h - 3])
                cylinder(h=3, d=body_od + 10);
        }
        translate([0, 0, -1])
            cylinder(h=cap_h - 2.5, d=body_od - 2*wall);
        // cable exit toward the panel hinge (south)
        translate([0, -12, cap_h - 6])
            cylinder(h=12, d=7);
    }
}

module solar_panel() {
    cap_top = house_z + body_h;
    // standoff brackets on the south edge, so the panel clears the cap
    color([0.10, 0.10, 0.10])
        for (x = [-18, 10])
            translate([x, -body_od/2 - 10, cap_top - 3])
                cube([8, 22, 16]);

    // hinge above the cap, just south of the body, panel faces North (+Y)
    translate([0, -body_od/2 - 6, cap_top + 10])
        rotate([panel_tilt, 0, 0])
            translate([-panel_w/2, 0, 0]) {
                // aluminium frame
                color([0.18, 0.18, 0.20])
                    cube([panel_w, panel_l, panel_t]);
                // cell field
                color([0.08, 0.20, 0.45])
                    translate([4, 4, panel_t - 1.4])
                        cube([panel_w - 8, panel_l - 8, 1.4]);
                cell_w = (panel_w - 14) / 4;
                cell_l = (panel_l - 14) / 3;
                for (i = [0:3], j = [0:2])
                    color([0.12, 0.32, 0.62])
                        translate([6 + i*(cell_w + 1.5), 6 + j*(cell_l + 1.5), panel_t - 0.5])
                            cube([cell_w, cell_l, 0.6]);
            }
}

module saddle() {
    color([0.07, 0.07, 0.08])
    translate([0, 0, saddle_z])
    difference() {
        hull() {
            cylinder(h=saddle_h, d=50);
            translate([30, 0, saddle_h/2])
                cube([10, 38, saddle_h], center=true);
        }
        translate([0, 0, -1])
            linear_extrude(height=saddle_h + 2)
                offset(delta=0.7)
                    star_profile();
        for (z = [9, saddle_h - 9])
            translate([0, 0, z])
                rotate([0, 90, 0])
                    cylinder(h=80, d=6.2, center=true);
    }
    color([0.50, 0.50, 0.52])
    for (z = [saddle_z + 9, saddle_z + saddle_h - 9])
        translate([28, 0, z])
            rotate([0, 90, 0]) {
                cylinder(h=8, d=11, $fn=6);
                cylinder(h=20, d=6);
            }
}

module housing() {
    translate([0, 0, house_z]) {
        battery_cup();
        translate([0, 0, batt_h])
            electronics_can();
        translate([0, 0, batt_h + elec_h])
            diffuser();
        translate([0, 0, batt_h + elec_h + diff_h])
            top_cap();
    }
    solar_panel();
    saddle();
}

module assembly() {
    star_picket();
    housing();
    if (view == "full")
        ground_cutaway();
}

assembly();
