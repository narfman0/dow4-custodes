# Adeptus Custodes for Dawn of War IV

A faction pack for [DoW4 Factions](https://github.com/narfman0/dow4-factions): **Adeptus Custodes** as its own entry in the
skirmish lobby, playing on the Space Marines rules. Single-player skirmish only.

**Status:** experimental. Its AI wins check matches; nobody has played it by hand yet.

<!-- base -->
![Adeptus Custodes: units and buildings in the game](docs/base.jpg)
<!-- /base -->

## Commanders

| Commander | Rules of | |
|---|---|---|
| Trajann Valoris | `unit_spm_primarch_lion` | Captain-General of the Ten Thousand, bearer of the Watcher's Axe (Primarch rules). |
| Shield-Captain | `unit_spm_phoboscptuniq_default` | Master of the stances, sent ahead of the host (Phobos Captain rules). |
| Allarus Shield-Captain | `unit_spm_termcptuniq_default` | Strikes from golden light in Allarus plate (Terminator Captain rules). |
| Shield-Captain on Dawneagle Jetbike | `unit_spm_chaplainuniq_default` | Leads the charge from the saddle (Chaplain rules). |
| Knight-Centura | `unit_spm_chflibruniq_default` | Sister of Silence whose presence smothers the warp (Chief Librarian rules). |

## Units

| Adeptus Custodes | Space Marines unit it is a twin of |
|---|---|
| Prosecutors | `unit_spm_infiltrat*` |
| Custodian Guard | `unit_spm_intercessor*` |
| Custodian Guard (Pyrithite Spears) | `unit_spm_infernus*` |
| Vigilators | `unit_spm_asintercessor*` |
| Venatari Custodians | `unit_spm_asintjumppack*` |
| Custodian Guard (Sentinel Blades) | `unit_spm_bladeguard*` |
| Sagittarum Guard | `unit_spm_eliminator*` |
| Custodian Wardens | `unit_spm_eradic*` |
| Allarus Custodians | `unit_spm_terminator*` |
| Vertus Praetors | `unit_spm_outrider*` |
| Contemptor-Achillus Dreadnought | `unit_spm_dreadnoughtrdm*` |
| Telemon Heavy Dreadnought | `unit_spm_invictor*` |
| Pallas Grav-Attack | `unit_spm_gladiator_reaper*` |
| Caladius Grav-Tank | `unit_spm_gladiator_valiant*` |
| Coronus Grav-Carrier | `unit_spm_repulsorexec*` |
| Trajann Valoris | `unit_spm_primarch*` |
| Allarus Shield-Captain | `unit_spm_termcptuniq*` |
| Shield-Captain | `unit_spm_phoboscptuniq*` |
| Knight-Centura | `unit_spm_chflibruniq*` |
| Shield-Captain on Dawneagle Jetbike | `unit_spm_chaplainuniq*` |

## Buildings

| Adeptus Custodes | Space Marines building it is a twin of |
|---|---|
| Golden Bastion | `bdg_spm_hq*` |
| Hall of Guardians | `bdg_spm_production1*` |
| Forge of the Ten Thousand | `bdg_spm_production2*` |
| Hall of Armouries | `bdg_spm_production3*` |
| Archivum | `bdg_spm_researchcenter*` |
| Teleportarium | `bdg_spm_redeployment*` |
| Listening Post | `bdg_spm_listeningpost*` |
| Plasma Generator | `bdg_spm_powergenerator*` |
| Power Node | `bdg_spm_powernode*` |
| Sentinel Turret | `bdg_spm_turretsmall*` |
| Auric Bunker | `bdg_spm_turretlarge*` |

## Install

1. Install the **DoW4 BepInEx Pack** from Nexus Mods and start the game once.
2. Download `DoW4Custodes-<version>.zip` from this repository's Releases page and unpack it into the game folder, next to
   `DawnOfWar4.exe`. It holds the shared plugin and this pack (`BepInEx/plugins/DoW4Factions/packs/cus/`). The zips of
   several factions go over each other; unpack the one with the highest version last, because each brings its own plugin.
3. Pick **Adeptus Custodes** in the skirmish lobby's faction list.

## Where the art comes from

The units are fan sculpts made for 3D printing, thinned, coloured, rigged and animated by this project. Skeletons, most animations, the
buildings and the voices are converted from Ultimate Apocalypse. None of it is ours: makers, pages and licences are in
[CREDITS.md](CREDITS.md). The converted sculpts are for non-commercial use only.

## What is in this repository

Data tables (`pack/*.json`) and the fitting scripts (`art/`), MIT licence. Models, pictures and audio are in the release zips only and are not
under that licence. The original print files are in neither.

Unofficial fan project. Warhammer 40,000 and Dawn of War are trademarks of Games Workshop; Dawn of War IV
is by KING Art Games.

## Screenshots

<!-- shots -->
![Adeptus Custodes fighting Orks in a test run](docs/match.jpg)

*All pictures are from test runs that place the faction's units and buildings on the map at once; in the one above Orks were put next to them.*

### Unit pictures

| | | |
|---|---|---|
| ![Trajann Valoris](docs/units/trajann.jpg)<br>Trajann Valoris | ![Shield-Captain](docs/units/shield_captain.jpg)<br>Shield-Captain | ![Allarus Shield-Captain](docs/units/allarus_captain.jpg)<br>Allarus Shield-Captain |
| ![Shield-Captain on Dawneagle Jetbike](docs/units/dawneagle_captain.jpg)<br>Shield-Captain on Dawneagle Jetbike | ![Knight-Centura](docs/units/knight_centura.jpg)<br>Knight-Centura | ![Custodian Guard](docs/units/custodian_guard.jpg)<br>Custodian Guard |
| ![Custodian Guard (Sentinel Blades)](docs/units/custodian_sentinel.jpg)<br>Custodian Guard (Sentinel Blades) | ![Custodian Wardens](docs/units/custodian_warden.jpg)<br>Custodian Wardens | ![Sagittarum Guard](docs/units/sagittarum.jpg)<br>Sagittarum Guard |
| ![Venatari Custodians](docs/units/venatari.jpg)<br>Venatari Custodians | ![Allarus Custodians](docs/units/allarus.jpg)<br>Allarus Custodians | ![Prosecutors](docs/units/prosecutor.jpg)<br>Prosecutors |
| ![Vigilators](docs/units/vigilator.jpg)<br>Vigilators | ![Vertus Praetors](docs/units/praetor.jpg)<br>Vertus Praetors | ![Contemptor-Achillus Dreadnought](docs/units/achillus.jpg)<br>Contemptor-Achillus Dreadnought |
| ![Telemon Heavy Dreadnought](docs/units/telemon.jpg)<br>Telemon Heavy Dreadnought | ![Pallas Grav-Attack](docs/units/pallas.jpg)<br>Pallas Grav-Attack | ![Caladius Grav-Tank](docs/units/caladius.jpg)<br>Caladius Grav-Tank |
| ![Coronus Grav-Carrier](docs/units/coronus.jpg)<br>Coronus Grav-Carrier |  |  |

### Building pictures

| | | |
|---|---|---|
| ![Golden Bastion](docs/buildings/bld_hq.jpg)<br>Golden Bastion | ![Hall of Guardians](docs/buildings/bld_barracks.jpg)<br>Hall of Guardians | ![Forge of the Ten Thousand](docs/buildings/bld_machine_shrine.jpg)<br>Forge of the Ten Thousand |
| ![Hall of Armouries](docs/buildings/bld_hall.jpg)<br>Hall of Armouries | ![Archivum](docs/buildings/bld_librarium.jpg)<br>Archivum | ![Teleportarium](docs/buildings/bld_teleporter.jpg)<br>Teleportarium |
| ![Listening Post](docs/buildings/bld_listening_post.jpg)<br>Listening Post | ![Plasma Generator](docs/buildings/bld_generator.jpg)<br>Plasma Generator | ![Power Node](docs/buildings/bld_powernode.jpg)<br>Power Node |
| ![Sentinel Turret](docs/buildings/bld_turret.jpg)<br>Sentinel Turret | ![Auric Bunker](docs/buildings/bld_bunker.jpg)<br>Auric Bunker |  |
<!-- /shots -->
