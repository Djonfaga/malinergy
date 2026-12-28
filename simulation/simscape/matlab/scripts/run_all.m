% Run every inverter study. Needs MATLAB with Simulink and Simscape Electrical, and
% the file written by "mali-energy build" in simulation/core.
addpath(fileparts(fileparts(mfilename('fullpath'))));
mali.runStudies();
