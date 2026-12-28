function [dx, e, y] = control(x, v, i, t, pRef, c)
%CONTROL Control law of the solar inverter, the same as in reference.py.
%
%   x     states: current integrators d and q, angle of the phase-locked loop
%         against the grid, its integrator, measured voltage d and q
%   v, i  phase voltages and currents at the connection point, volt and ampere
%   t     time in seconds
%   pRef  power asked for, per unit
%   c     parameters from mali.inverterParameters, as a vector
%
%   dx    derivatives of the states
%   e     phase voltages the inverter produces, volt
%   y     power, reactive power, angle error, current, all per unit or radian
%#codegen
    wNom = c(1); vPeak = c(2); iPeak = c(3);
    kpI = c(4); kiI = c(5); kpPll = c(6); kiPll = c(7);
    xFilter = c(8); delay = c(9); limit = c(10); qRef = c(11);

    gamma = x(1:2); delta = x(3); xPll = x(4); vm = x(5:6);
    theta = wNom * t + delta;
    shift = [0; -2*pi/3; 2*pi/3];
    toDq = @(abc) (2/3) * [cos(theta + shift).'; -sin(theta + shift).'] * abc;
    vdq = toDq(v) / vPeak;
    idq = toDq(i) / iPeak;

    % Current references. The controller knows the delayed voltage only.
    size = max(hypot(vm(1), vm(2)), 0.2);
    ref = [pRef; -qRef] / size;
    if norm(ref) > limit
        ref = ref * limit / norm(ref);
    end

    % Current control. It compensates its own filter; it cannot know the grid.
    err = ref - idq;
    vc = kpI * err + gamma + vm + xFilter * [-idq(2); idq(1)];

    % Phase-locked loop: turn until the measured voltage has no q part.
    slip = vm(2) / size;

    dx = [kiI * err; kpPll * slip + xPll; kiPll * slip; (vdq - vm) / delay];
    e = vPeak * (vc(1) * cos(theta + shift) - vc(2) * sin(theta + shift));
    y = [vdq.' * idq; vdq(2)*idq(1) - vdq(1)*idq(2); delta; norm(idq)];
end
