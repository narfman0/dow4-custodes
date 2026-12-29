
import zipfile,sys,io,os,tarfile
R=os.environ["KIT_ARCHIVES"].rstrip("/")+"/"
W=[("02_Troops/Custodian Guard (Spear) [jimsbeanz].zip","g2",["cus2_body","cus2_head","cus2_L","cus2_R"]),
("02_Troops/Custodian Guard (Sword and Shield) [jimsbeanz].zip","g3",["cus03_"]),
("03_Elite/Custodian Warden (Spear) [jimsbeanz].zip","g1",["cus_"]),
("01_HQ/Trajann - Captain General Kitten.zip","traj",[".stl"]),
("03_Elite/Allarus Terminator Builder.zip","alcap",["Allarus Captain/Parts/"]),
("03_Elite/Allarus Terminator Builder.zip","al1",["Allarus Kit 1/"]),
("other/Adeptus Custodes Achillus Dreadnought.zip","ach",[".stl"]),
("other/Adeptus Custodes Telemon Heavy Dreadnought.zip","tel",["Kit 1/"]),
("other/Adeptus Custodes Dawneagle Jetbikes.zip","jet",["Jetbike.stl","Jetbike_Rider","Jet_bike.stl"]),
("other/Adeptus Custodes Saittarium Guard.zip","sag",[".stl"]),
("other/Adeptus Custodes Venatari Builder.zip","ven",["Legs 1A","Torso","Helmet","Head","Lance V","Lance Arm V1","Pauldron L V","Pauldron R","Wing","Pack"]),
("other/Adeptus Custodes Caladius Grav-Tank.zip","cal",[".stl"]),
("other/Adeptus Custodes Pallas.zip","pal",["Pallas/P","Pallas/Body","Pallas/Pod","Pallas/Wing","Pallas/Arach"]),
("other/Adeptus Custodes Coronus Grav Carrier.zip","cor",[".stl"]),
("other/Sisters of Silence.zip","sis",["Sister of Silence variants/","Silence/silent"]),
("01_HQ/Shield-Captain with Axe_Custodian Guard  [Davey_With_Gravey].zip","cap2",[".stl"]),
("non-codex models/Troops/no-noise-vicky_Sisters of silence.zip","sos1",["vigilator5fixed"]),
("parts/Legio Custodes Pyrithite Spears [MikeTitan].zip","pyr",[".stl"]),
("03_Elite/Custodian Warden (Vexilus Praetor) [leesedrenfort].zip","vex",["Banner"]),
("03_Elite/Allarus Terminator Builder.zip","al2",["Allarus Kit 2/"]),
("other/Adeptus Custodes Emperor Lion Guard.zip","lion",["Rider Torso","R Arm Lance"]),
]
out=tarfile.open(fileobj=sys.stdout.buffer,mode="w|gz",compresslevel=1)
ONLY=set(sys.argv[1:])
for f,d,keys in W:
    if ONLY and d not in ONLY: continue
    z=zipfile.ZipFile(R+f)
    for i in z.infolist():
        n=i.filename
        if not n.lower().endswith((".stl",".obj")) or not any(k.lower() in n.lower() for k in keys) or "Supported" in n: continue
        b=z.read(i); t=tarfile.TarInfo(d+"/"+n.split("/")[-1].replace(" ","_")); t.size=len(b); out.addfile(t,io.BytesIO(b))
out.close()
