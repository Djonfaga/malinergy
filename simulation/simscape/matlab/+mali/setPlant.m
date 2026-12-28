function setPlant(modelName, p, event)
%SETPLANT Put the numbers of one plant and one event into the model.
%
%   P comes from mali.inverterParameters. EVENT has the fields powerStep, powerTime,
%   voltageStep and voltageTime; steps are per unit, times in seconds.

    at = @(name) [modelName '/' name];
    text = @(value) num2str(value, 15);
    vPeak = p.Vbase * sqrt(2/3);

    for part = {'Filter', p.Rf, p.Lf; 'Grid impedance', p.Rg, p.Lg}.'
        set_param(at(part{1}), 'R', text(part{2}), 'R_unit', 'Ohm', ...
            'L', text(part{3}), 'L_unit', 'H');
    end
    set_param(at('Power asked for'), 'Time', text(event.powerTime), ...
        'Before', text(p.Pset), 'After', text(p.Pset + event.powerStep));
    set_param(at('Grid voltage'), 'Time', text(event.voltageTime), ...
        'Before', text(vPeak), 'After', text(vPeak * (1 + event.voltageStep)));

    % The order is the one mali.control expects.
    numbers = [p.wNom, vPeak, p.Ibase * sqrt(2), p.Kp_i / p.Zbase, p.Ki_i / p.Zbase, ...
        p.Kp_pll, p.Ki_pll, p.wNom * p.Lf / p.Zbase, p.controlDelay, p.currentLimit, p.Qset];
    set_param(at('Numbers'), 'Value', mat2str(numbers, 15), 'VectorParams1D', 'on');
end
