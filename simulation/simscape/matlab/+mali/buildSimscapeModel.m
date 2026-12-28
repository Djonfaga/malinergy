function buildSimscapeModel(modelName)
%BUILDSIMSCAPEMODEL Build the solar plant and its grid in Simscape Electrical.
%
%   The model is built by this script, so it stays readable text under version
%   control:
%
%     inverter -- filter -- connection point -- grid impedance -- grid voltage
%
%   The three phases, the filter and the grid are Simscape Electrical components.
%   The control is mali.control, called from MATLAB Function blocks. The numbers of
%   a plant and of an event are set afterwards with mali.setPlant.

    if bdIsLoaded(modelName)
        close_system(modelName, 0);
    end
    new_system(modelName);
    load_system('ee_lib');
    load_system('nesl_utility');
    at = @(name) [modelName '/' name];

    % --- the electrical circuit
    source = 'ee_lib/Sources/Controlled Voltage Source (Three-Phase)';
    rlc = 'ee_lib/Passive/RLC Assemblies/RLC (Three-Phase)';
    earth = 'ee_lib/Connectors & References/Electrical Reference';
    add_block(source, at('Inverter'), 'Position', [440 200 480 240]);
    add_block(source, at('Grid'), 'Position', [840 200 880 240]);
    add_block(rlc, at('Filter'), 'Position', [520 200 560 240], ...
        'component_structure', 'ee.enum.rlc.structure.SeriesRL');
    add_block(rlc, at('Grid impedance'), 'Position', [740 200 780 240], ...
        'component_structure', 'ee.enum.rlc.structure.SeriesRL');
    add_block('ee_lib/Sensors & Transducers/Current and Voltage Sensor (Three-Phase)', ...
        at('Connection point'), 'Position', [620 200 680 260], ...
        'vMeasurementType', 'ee.enum.vmeasurement.lg');
    add_block(earth, at('Earth 1'), 'Position', [440 320 460 340]);
    add_block(earth, at('Earth 2'), 'Position', [840 320 860 340]);
    add_block(sprintf('nesl_utility/Solver\nConfiguration'), at('Solver'), ...
        'Position', [540 320 580 350]);

    % --- time, events and the numbers of the plant
    add_block('simulink/Sources/Clock', at('Time'), 'Position', [40 420 60 440]);
    add_block('simulink/Sources/Step', at('Power asked for'), 'Position', [40 280 70 310]);
    add_block('simulink/Sources/Step', at('Grid voltage'), 'Position', [560 440 590 470]);
    add_block('simulink/Sources/Constant', at('Numbers'), 'Position', [40 340 90 370]);

    % --- the control. Two blocks call the same function: the voltage the inverter
    % produces does not depend on the voltage measured at that instant, and with
    % separate blocks Simulink can see that.
    code = 'simulink/User-Defined Functions/MATLAB Function';
    add_block(code, at('Control'), 'Position', [180 200 320 270]);
    setScript(at('Control'), [ ...
        'function e = f(x, i, t, pRef, c)' newline ...
        '[~, column] = mali.control(x, zeros(3, 1), i(:), t, pRef, c);' newline ...
        'e = column.'';' newline]);
    add_block(code, at('Change of states'), 'Position', [180 320 320 410]);
    setScript(at('Change of states'), [ ...
        'function [dx, y] = f(x, v, i, t, pRef, c)' newline ...
        '[dx, ~, y] = mali.control(x, v(:), i(:), t, pRef, c);' newline]);
    add_block(code, at('Three phases'), 'Position', [640 420 760 460]);
    setScript(at('Three phases'), [ ...
        'function v = f(size, t)' newline ...
        'v = size * cos(2 * pi * 50 * t + [0, -2*pi/3, 2*pi/3]);' newline]);
    add_block('simulink/Continuous/Integrator', at('States'), ...
        'Position', [180 80 220 120], 'InitialCondition', '[0; 0; 0; 0; 1; 0]');
    add_block('simulink/Sinks/To Workspace', at('Record'), 'Position', [360 380 420 410], ...
        'VariableName', 'y', 'SaveFormat', 'Structure With Time');

    % --- between the circuit and the control
    toCircuit = sprintf('nesl_utility/Simulink-PS\nConverter');
    toControl = sprintf('nesl_utility/PS-Simulink\nConverter');
    add_block(toCircuit, at('To inverter'), 'Position', [380 200 400 220], 'Unit', 'V');
    add_block(toCircuit, at('To grid'), 'Position', [800 400 820 420], 'Unit', 'V');
    add_block(toControl, at('Voltage'), 'Position', [700 300 720 320], 'Unit', 'V');
    add_block(toControl, at('Current'), 'Position', [700 340 720 360], 'Unit', 'A');

    connections = {
        'States/1', 'Control/1'
        'States/1', 'Change of states/1'
        'Voltage/1', 'Change of states/2'
        'Current/1', 'Control/2'
        'Current/1', 'Change of states/3'
        'Time/1', 'Control/3'
        'Time/1', 'Change of states/4'
        'Power asked for/1', 'Control/4'
        'Power asked for/1', 'Change of states/5'
        'Numbers/1', 'Control/5'
        'Numbers/1', 'Change of states/6'
        'Change of states/1', 'States/1'
        'Change of states/2', 'Record/1'
        'Control/1', 'To inverter/1'
        'Grid voltage/1', 'Three phases/1'
        'Time/1', 'Three phases/2'
        'Three phases/1', 'To grid/1'
        'To inverter/RConn1', 'Inverter/LConn1'
        'To grid/RConn1', 'Grid/LConn1'
        'Inverter/RConn1', 'Filter/LConn1'
        'Filter/RConn1', 'Connection point/LConn1'
        'Connection point/RConn3', 'Grid impedance/LConn1'
        'Grid impedance/RConn1', 'Grid/RConn1'
        'Inverter/LConn2', 'Earth 1/LConn1'
        'Grid/LConn2', 'Earth 2/LConn1'
        'Solver/RConn1', 'Earth 1/LConn1'
        'Connection point/RConn1', 'Voltage/LConn1'
        'Connection point/RConn2', 'Current/LConn1'
    };
    for k = 1:size(connections, 1)
        add_line(modelName, connections{k, 1}, connections{k, 2}, 'autorouting', 'on');
    end

    set_param(modelName, 'Solver', 'ode23t', 'MaxStep', '2e-4', 'RelTol', '1e-5', ...
        'AbsTol', '1e-7', 'ReturnWorkspaceOutputs', 'on');
end

function setScript(block, text)
    configuration = get_param(block, 'MATLABFunctionConfiguration');
    configuration.FunctionScript = text;
end
