# SPDX-License-Identifier: GPL-3.0-or-later
group('09  |  湖水   •   Wind and wake')
lake=box('Lake',(-1450,-840,-3.0),(9500,5200,6),water)
# Long waves on the foreground; fine capillary waves and scull wake in shader.
# Ocean uses an animated repeatable FFT patch for low amplitude geometry.
if 'ocean' in args:
 lake.location.z-=.46
 # Projected density follows the path; continue past the opposite shores
 X,Y=np.meshgrid(np.r_[np.linspace(-4200,-500,133,endpoint=False),np.linspace(-500,-85,268,endpoint=False),np.linspace(-85,100,644),np.linspace(102,940,71)],np.r_[np.linspace(-2400,-335,155,endpoint=False),np.linspace(-335,-104,208,endpoint=False),np.linspace(-104,36,505),np.linspace(37,950,102)])
 g=grid('风场 | Gravity waves',np.stack([X,Y,X*0],axis=-1),water)
 om=g.modifiers.new('轻风 • Capillary range','OCEAN');om.geometry_mode='DISPLACE';om.resolution=12;om.viewport_resolution=7;om.spatial_size=147;om.wave_scale=.020;om.wind_velocity=3.25;om.wave_scale_min=.124;om.depth=2.4
 om.filepath='//cache_ocean/';om.wave_alignment=.25;om.wave_direction=.42;om.random_seed=115;om.choppiness=.7
 for f,t in [(1,1.0),(720,30.95833)]:key(om,f,'time',t)
 lin(g)

