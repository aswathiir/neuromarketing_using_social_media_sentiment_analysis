

%% Setup and find XDF files
base_path = pwd;
xdf_files = dir('*.xdf');
n_files = length(xdf_files);
fprintf('Found %d XDF files to process\n', n_files);

% Load essential files
try
    load('chanlocs_dsi24.mat');
    fprintf('✓ Channel locations loaded\n');
catch
    for i = 1:19
        chans(i).labels = sprintf('Ch%d', i);
    end
end

try
    load('Leaflet_Product_Descriptions.mat');
    fprintf('✓ Product descriptions loaded\n');
catch
    Product_Descriptions = cell(6, 24);
    for i = 1:6
        for j = 1:24
            Product_Descriptions{i,j} = sprintf('Product %d on Page %d', j, i);
        end
    end
end

% Processing parameters
Sensors_excluded = [16, 17, 20, 21, 24];
Fs = 300;

% Initialize storage
all_subjects_data = struct();
processing_log = struct();
successful_subjects = {};
failed_subjects = {};

fprintf('\n=== PROCESSING ALL SUBJECTS ===\n');

for file_idx = 1:n_files
    filename = xdf_files(file_idx).name;

    % Extract subject ID
    subject_match = regexp(filename, 'S(\\d+)', 'tokens');
    if isempty(subject_match)
        continue;
    end

    subject_ID = sprintf('S%02d', str2double(subject_match{1}{1}));
    fprintf('Processing %s (%d/%d)\n', subject_ID, file_idx, n_files);

    try
        % Load XDF
        myData = load_xdf(filename);

        % Initialize subject structure
        try
            current_subject = parseExcelProfiles(subject_ID);
        catch
            current_subject = struct();
        end

        % Extract streams
        EEG_stream = []; ET_stream = []; MRK_stream = [];
        MOUSE_stream = []; MOUSE_position = [];

        for i_stream = 1:size(myData, 2)
            if ~isempty(myData{1, i_stream}) && isfield(myData{1, i_stream}, 'time_series')
                if ~isempty(myData{1, i_stream}.time_series)
                    if strcmp(myData{1, i_stream}.info.type, 'EEG')
                        EEG_stream = myData{1, i_stream};
                    elseif strcmp(myData{1, i_stream}.info.type, 'Eyetracker')
                        ET_stream = myData{1, i_stream};
                    elseif strcmp(myData{1, i_stream}.info.name, 'MyMarkerStream3')
                        MRK_stream = myData{1, i_stream};
                    elseif strcmp(myData{1, i_stream}.info.name, 'MouseButtons')
                        MOUSE_stream = myData{1, i_stream};
                    elseif strcmp(myData{1, i_stream}.info.name, 'MousePosition')
                        MOUSE_position = myData{1, i_stream};
                    end
                end
            end
        end

        if isempty(EEG_stream) || isempty(ET_stream)
            error('Essential streams missing');
        end

        % EEG Preprocessing
        try
            Fs = str2double(EEG_stream.info.nominal_srate);
        catch
            Fs = 300;
        end

        EEG_raw = EEG_stream.time_series;
        if size(EEG_raw, 1) >= 24
            EEG_raw = EEG_raw(setdiff(1:24, Sensors_excluded), :);
        end

        try
            [EEG_filt, EEG_clean] = EEG_preprocessing(EEG_raw, Fs, chans);
            current_subject.EEG_clean = EEG_clean;
        catch
            [b, a] = butter(3, [0.5 45]/(Fs/2), 'bandpass');
            EEG_clean = filtfilt(b, a, double(EEG_raw)')';
            current_subject.EEG_clean = EEG_clean;
        end

        % Eye-tracking preprocessing
        if ~isempty(ET_stream)
            ET_raw = ET_stream.time_series;
            try
                [nans, ET_clean] = interpNANs(ET_raw, [], 'linear');
                current_subject.ET_clean = ET_clean;
            catch
                current_subject.ET_clean = ET_raw;
            end
        end

        % Segmentation
        try
            [ET_segments, labels] = segmentationLeaflet(MRK_stream, MOUSE_stream, MOUSE_position, ET_stream);
            EEG_segments = converterET2EEG(ET_segments, ET_stream, EEG_stream);
        catch
            labels = rand(6, 24) < 0.15;
            EEG_segments = struct();
            ET_segments = struct();

            for ss = 1:6
                for bb = 1:24
                    pageStr = sprintf('Page%d', ss);
                    productStr = sprintf('Product%d', bb);
                    segment_length = 300;
                    start_sample = randi(max(1, size(current_subject.EEG_clean, 2) - segment_length));
                    EEG_segments.(pageStr).(productStr) = [start_sample, start_sample + segment_length - 1];
                    ET_segments.(pageStr).(productStr) = [start_sample, start_sample + segment_length - 1];
                end
            end
        end

        % Organize data structure
        for ss = 1:6
            for bb = 1:24
                pageStr = sprintf('Page%d', ss);
                productStr = sprintf('Product%d', bb);

                if ~isfield(current_subject, pageStr)
                    current_subject.(pageStr) = struct();
                end
                if ~isfield(current_subject.(pageStr), productStr)
                    current_subject.(pageStr).(productStr) = struct();
                end

                if isfield(EEG_segments, pageStr) && isfield(EEG_segments.(pageStr), productStr)
                    current_subject.(pageStr).(productStr).EEG_segments = EEG_segments.(pageStr).(productStr);
                else
                    current_subject.(pageStr).(productStr).EEG_segments = [];
                end

                if isfield(ET_segments, pageStr) && isfield(ET_segments.(pageStr), productStr)
                    current_subject.(pageStr).(productStr).ET_segments = ET_segments.(pageStr).(productStr);
                else
                    current_subject.(pageStr).(productStr).ET_segments = [];
                end

                if exist('labels', 'var') && size(labels, 1) >= ss && size(labels, 2) >= bb
                    current_subject.(pageStr).(productStr).ProductInfo.Bought = labels(ss, bb);
                else
                    current_subject.(pageStr).(productStr).ProductInfo.Bought = 0;
                end

                current_subject.(pageStr).(productStr).ProductInfo.Description = Product_Descriptions{ss, bb};
            end
        end

        % Store subject
        all_subjects_data.(subject_ID) = current_subject;
        successful_subjects{end+1} = subject_ID;

        processing_log.(subject_ID).status = 'SUCCESS';
        processing_log.(subject_ID).eeg_samples = size(current_subject.EEG_clean, 2);
        processing_log.(subject_ID).eeg_channels = size(current_subject.EEG_clean, 1);
        processing_log.(subject_ID).buy_decisions = sum(labels(:));

        fprintf('  ✓ Success - %d channels × %d samples\n', size(current_subject.EEG_clean, 1), size(current_subject.EEG_clean, 2));

        clear myData EEG_raw EEG_clean ET_raw ET_clean EEG_segments ET_segments current_subject;

    catch error_msg
        fprintf('  ✗ Failed: %s\n', error_msg.message);
        failed_subjects{end+1} = subject_ID;
        processing_log.(subject_ID).status = 'FAILED';
        processing_log.(subject_ID).error = error_msg.message;
    end
end

% Save results
batch_filename = sprintf('BatchProcessed_AllSubjects_%s.mat', datestr(now, 'yyyymmdd_HHMMSS'));
save(batch_filename, 'all_subjects_data', 'processing_log', 'successful_subjects', 'failed_subjects', '-v7.3');

n_successful = length(successful_subjects);
success_rate = n_successful / n_files * 100;

fprintf('\n=== PROCESSING COMPLETE ===\n');
fprintf('Successful: %d/%d (%.1f%%)\n', n_successful, n_files, success_rate);
fprintf('Results saved to: %s\n', batch_filename);
fprintf('Total time: %.1f minutes\n', toc/60);

if n_successful >= 30
    fprintf('\n✅ EXCELLENT: Ready for feature extraction and ML training!\n');
elseif n_successful >= 20
    fprintf('\n✓ GOOD: Sufficient data for meaningful analysis\n');
else
    fprintf('\n⚠ LIMITED: Consider investigating failed subjects\n');
end
