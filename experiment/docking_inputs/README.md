# ESR1 GNINA docking inputs and run status

- Receptor coordinates: RCSB PDB 3ERT, chain A protein atoms only; waters and all hetero atoms removed. GNINA can read receptor PDB files directly.
- Co-crystal ligand: OHT (4-hydroxytamoxifen), extracted with its 3ERT coordinates and saved as `3ert_oht_crystal.sdf`.
- Candidate set: top 20 rows of `experiment/activity.csv` by predicted pIC50 descending, tie-broken by ChEMBL ID; 3D input conformers generated from the representative SMILES.
- Status: no docking was run. The `gnina/gnina` image was absent locally and `docker pull` failed because the Docker daemon could not resolve registry/CDN hosts and reported no HTTPS proxy. `docking.csv` records the blocked control and all candidate IDs; affinity, CNN pose score, and redocking RMSD are blank rather than fabricated.
