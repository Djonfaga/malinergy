function runStudies(outputDir)
%RUNSTUDIES Run the inverter studies in Simscape Electrical.
%
%   Writes the same tables as the Python version, by default to data/matlab. They
%   are committed, so the two can be compared on a machine without MATLAB:
%   "mali-simscape --studies compare".

    if nargin < 1 || isempty(outputDir)
        here = fileparts(fileparts(mfilename('fullpath')));
        outputDir = fullfile(here, '..', 'data', 'matlab');
    end
    if ~isfolder(outputDir)
        mkdir(outputDir);
    end
    model = 'mali_solar_plant';
    mali.buildSimscapeModel(model);
    cleanup = onCleanup(@() close_system(model, 0));

    points = mali.gridStrength(mali.caseData());
    plants = cell(1, numel(points));
    for k = 1:numel(points)
        plants{k} = mali.inverterParameters(points(k));
    end

    step = struct('powerStep', 0.1, 'powerTime', 0.4, 'voltageStep', 0, 'voltageTime', 0.5);
    dip = struct('powerStep', 0, 'powerTime', 0.4, 'voltageStep', -0.4, 'voltageTime', 0.5);
    study(model, plants, step, 1.0, fullfile(outputDir, 'step_response.csv'));
    study(model, plants, dip, 1.2, fullfile(outputDir, 'voltage_dip.csv'));

    % The same inverter on weaker and weaker grids, and once with a loop that is
    % twice as fast.
    ratios = [8 5 3 2 1.5 1.2 1.0 1.5];
    bandwidths = [20 20 20 20 20 20 20 40];
    plants = cell(1, numel(ratios));
    for k = 1:numel(ratios)
        name = sprintf('scr_%.1f', ratios(k));
        if bandwidths(k) ~= 20
            name = sprintf('%s_%d_hz', name, bandwidths(k));
        end
        point = struct('plant', name, 'vn_kv', 33, ...
            'plant_mw', 52.6 * 0.95, 'scr', ratios(k), 'pll_bandwidth_hz', bandwidths(k));
        z = point.vn_kv^2 / (ratios(k) * 52.6);
        point.grid_r_ohm = z / hypot(1, 6);
        point.grid_l_h = 6 * point.grid_r_ohm / (2 * pi * 50);
        plants{k} = mali.inverterParameters(point);
    end
    study(model, plants, step, 1.0, fullfile(outputDir, 'strength_sweep.csv'));
end

function study(model, plants, event, duration, file)
    rows = struct([]);
    for k = 1:numel(plants)
        mali.setPlant(model, plants{k}, event);
        out = sim(model, 'StopTime', num2str(duration));
        metrics = mali.extractMetrics(out, plants{k});
        fprintf('  %-20s stable %d  power %.4f  angle %6.2f deg  current %.3f\n', ...
            metrics.design, metrics.stable, metrics.final_p_pu, ...
            min(metrics.max_angle_error_deg, 999), metrics.max_current_pu);
        if isempty(rows), rows = metrics; else, rows(end + 1) = metrics; end %#ok<AGROW>
    end
    writetable(struct2table(rows, 'AsArray', true), file);
    fprintf('%s\n', file);
end
