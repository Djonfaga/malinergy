function metrics = extractMetrics(simOut, p)
%EXTRACTMETRICS The same figures the Python version reports for a run.

    recorded = simOut.get('y');
    time = recorded.time;
    values = squeeze(recorded.signals.values);
    if size(values, 1) == 4 && size(values, 2) ~= 4
        values = values.';
    end
    power = values(:, 1); angle = values(:, 3); current = values(:, 4);

    tail = time >= time(end) * 0.75;
    settled = time >= 0.3;              % after the plant has started
    ripple = max(power(tail)) - min(power(tail));
    diverged = any(~isfinite(power)) || max(current) > 5 || max(abs(angle)) > pi;

    metrics = struct();
    metrics.design = p.name;
    metrics.scr = round(p.scr, 5);
    metrics.stable = ~diverged && ripple < 0.02;
    metrics.diverged = diverged;
    if diverged
        metrics.final_p_pu = NaN;
    else
        metrics.final_p_pu = round(power(end), 5);
    end
    metrics.max_angle_error_deg = round(max(abs(angle(settled))) * 180 / pi, 5);
    metrics.max_current_pu = round(max(current(settled)), 5);
end
