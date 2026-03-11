See the introduction in the code it gives more details.

Built from the same 1D Model G equations used in Brendan's GUI explorer,

but refactored into a command-line batch search that scores each trial

against a Kelly-style proton target profile.

What it does

............

1) Builds a Kelly-style proton target from the electric Sachs form factor G_E^p(Q^2)
   using a Kelly-style relativistic inversion to rho(r).
2) Runs many 1D Model G simulations over a user-defined parameter grid.
3) Compares the final pY(x) profile against the Kelly target by shape only
   (normalized profile + mirrored surface profile x^2 rho), because in SQK the
   substrate-potential units are being used as a proxy rather than literal
   charge-density units.
4) Writes CSV rankings and a PNG comparing the best SQK candidate with the target.

Extra part:

Done — I made a plug-in scoring module for that workflow:

model_g_sqk_scoring_module_1a.py (originally).

Now made into 

model_g_particle_1d_proton_batch_search_1d.py

It is built around the logic we discussed: use the neutral/neutron-like branch to anchor the length 

scale via the Compton wavelength, use the proton-like branch to calibrate charge, and only then 

apply the Brown/LaViolette M/Q ratio to get an active-mass scale. That matches the book’s use of 

the Turing wavelength as the particle Compton wavelength, its treatment of Qy/ρy as the active-charge 

side, Sg as active gravitational mass, and the proton-like state as a secondary bifurcation off 

a neutral branch.

The module gives you three main entry points:

- score_neutron_branch(...)
- score_proton_branch(...)
- combine_neutron_proton_scores(...)
