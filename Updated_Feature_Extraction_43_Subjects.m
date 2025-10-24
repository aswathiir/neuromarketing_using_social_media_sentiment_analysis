
clear; clc; close all;
% Load the most recent batch processed data
data_files = dir('BatchProcessed_AllSubjects_*.mat');

[~, newest_idx] = max([data_files.datenum]);
load_filename = data_files(newest_idx).name;
fprintf('Loading: %s\n', load_filename);
load(load_filename);

n_subjects = length(successful_subjects);
fprintf('Processing %d subjects\n', n_subjects);

% Feature extraction parameters
Fs = 300;
frequency_bands = {
    'delta', [0.5, 4];
    'theta', [4, 8]; 
    'alpha', [8, 12];
    'beta', [12, 30];
    'gamma', [30, 45]
};

% Initialize storage
all_features = [];
all_labels = [];
subject_indices = [];
product_info = {};

fprintf('\nExtracting features...\n');

for subj_idx = 1:n_subjects
    subject_ID = successful_subjects{subj_idx};
    fprintf('Processing %s (%d/%d)\n', subject_ID, subj_idx, n_subjects);

    current_subject = all_subjects_data.(subject_ID);

    if ~isfield(current_subject, 'EEG_clean') || isempty(current_subject.EEG_clean)
        continue;
    end

    eeg_data = current_subject.EEG_clean;
    if size(eeg_data, 1) > size(eeg_data, 2)
        eeg_data = eeg_data';
    end

    n_channels = size(eeg_data, 1);
    subject_segments = 0;

    for page_num = 1:6
        for product_num = 1:24
            pageStr = sprintf('Page%d', page_num);
            productStr = sprintf('Product%d', product_num);

            if ~isfield(current_subject, pageStr) || ...
               ~isfield(current_subject.(pageStr), productStr) || ...
               ~isfield(current_subject.(pageStr).(productStr), 'EEG_segments') || ...
               isempty(current_subject.(pageStr).(productStr).EEG_segments)
                continue;
            end

            segments = current_subject.(pageStr).(productStr).EEG_segments;

            if isvector(segments) && length(segments) == 2
                segments = segments(:)';
            elseif ~ismatrix(segments)
                continue;
            end

            for seg_idx = 1:size(segments, 1)
                if size(segments, 2) < 2
                    continue;
                end

                start_sample = max(1, round(segments(seg_idx, 1)));
                end_sample = min(size(eeg_data, 2), round(segments(seg_idx, 2)));

                if start_sample >= end_sample
                    continue;
                end

                segment_eeg = eeg_data(:, start_sample:end_sample);
                segment_length = end_sample - start_sample + 1;

                if segment_length < Fs * 0.3
                    continue;
                end

                % Extract features for each channel
                segment_features = [];

                for ch = 1:n_channels
                    channel_signal = segment_eeg(ch, :);

                    if all(isnan(channel_signal)) || all(channel_signal == 0)
                        channel_features = zeros(1, 25);
                    else
                        % Time domain features
                        mean_amp = mean(abs(channel_signal));
                        rms_val = rms(channel_signal);
                        peak_to_peak = max(channel_signal) - min(channel_signal);
                        std_val = std(channel_signal);
                        var_val = var(channel_signal);
                        skew_val = skewness(channel_signal);
                        kurt_val = kurtosis(channel_signal);

                        % Zero crossing rate
                        zcr = sum(abs(diff(sign(channel_signal)))) / (2 * length(channel_signal));

                        % Frequency domain features
                        try
                            [psd, freqs] = pwelch(channel_signal, [], [], [], Fs);

                            % Band powers
                            band_powers = zeros(size(frequency_bands, 1), 1);
                            for i = 1:size(frequency_bands, 1)
                                band_range = frequency_bands{i, 2};
                                freq_mask = freqs >= band_range(1) & freqs <= band_range(2);
                                if sum(freq_mask) > 0
                                    band_powers(i) = trapz(freqs(freq_mask), psd(freq_mask));
                                end
                            end

                            % Relative powers
                            total_power = sum(band_powers) + eps;
                            rel_powers = band_powers / total_power;

                            spectral_centroid = sum(freqs .* psd) / sum(psd);
                            spectral_bandwidth = sqrt(sum(((freqs - spectral_centroid).^2) .* psd) / sum(psd));
                        catch
                            band_powers = zeros(5, 1);
                            rel_powers = zeros(5, 1);
                            spectral_centroid = 0;
                            spectral_bandwidth = 0;
                        end

                        % Hjorth parameters
                        try
                            activity = var(channel_signal);
                            mobility = sqrt(var(diff(channel_signal)) / var(channel_signal));
                            complexity = sqrt(var(diff(diff(channel_signal))) / var(diff(channel_signal))) / mobility;
                        catch
                            activity = 0;
                            mobility = 0;
                            complexity = 0;
                        end

                        channel_features = [mean_amp, rms_val, peak_to_peak, std_val, var_val, ...
                                          skew_val, kurt_val, zcr, band_powers', rel_powers', ...
                                          spectral_centroid, spectral_bandwidth, activity, mobility, complexity];
                    end

                    channel_features(~isfinite(channel_features)) = 0;
                    segment_features = [segment_features, channel_features];
                end

                % Store features and metadata
                all_features = [all_features; segment_features];
                subject_indices = [subject_indices; subj_idx];

                % Get label
                bought_label = 0;
                if isfield(current_subject.(pageStr).(productStr), 'ProductInfo') && ...
                   isfield(current_subject.(pageStr).(productStr).ProductInfo, 'Bought')
                    bought_label = current_subject.(pageStr).(productStr).ProductInfo.Bought;
                end
                all_labels = [all_labels; bought_label];

                % Store metadata
                product_info{end+1} = struct(...
                    'subject', subject_ID, ...
                    'subject_idx', subj_idx, ...
                    'page', page_num, ...
                    'product', product_num, ...
                    'segment', seg_idx, ...
                    'description', current_subject.(pageStr).(productStr).ProductInfo.Description, ...
                    'segment_length', segment_length ...
                );

                subject_segments = subject_segments + 1;
            end
        end
    end

    fprintf('  ✓ Extracted %d segments\n', subject_segments);
end

% Save features
features_filename = sprintf('Extracted_Features_AllSubjects_%s.mat', datestr(now, 'yyyymmdd_HHMMSS'));

fprintf('\n=== FEATURE EXTRACTION RESULTS ===\n');
fprintf('Total feature vectors: %d\n', size(all_features, 1));
fprintf('Features per vector: %d\n', size(all_features, 2));
fprintf('Buy decisions: %d (%.1f%%)\n', sum(all_labels), mean(all_labels)*100);

save(features_filename, 'all_features', 'all_labels', 'subject_indices', ...
     'product_info', 'successful_subjects', 'n_subjects', '-v7.3');

fprintf('Features saved to: %s\n', features_filename);

if size(all_features, 1) >= 1000
    fprintf('\n✅ EXCELLENT: %d segments extracted - ready for ML training!\n', size(all_features, 1));
elseif size(all_features, 1) >= 500
    fprintf('\n✓ GOOD: %d segments - sufficient for analysis\n', size(all_features, 1));
else
    fprintf('\n⚠ LIMITED: Only %d segments extracted\n', size(all_features, 1));
end

fprintf('\nNext: Run Corrected_ML_Analysis_43_Subjects.m\n');
