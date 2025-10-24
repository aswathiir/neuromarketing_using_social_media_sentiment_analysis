
base_path = 'C:\Users\lazya\OneDrive\Documents\sem 5\biomed\project\dataset\';
fprintf('=== NEUROMARKETING EEG ANALYSIS SETUP ===\n');
fprintf('Base directory: %s\n', base_path);
fprintf('\n=== VERIFYING REQUIRED FILES ===\n');

% Check if base directory exists
if ~exist(base_path, 'dir')
    error('Base directory does not exist: %s', base_path);
else
    fprintf('✓ Base directory found\n');
end

% Check for Dependencies folder
dependencies_path = fullfile(base_path, 'NeuMa_RawDataset_UsageCode', 'NeuroMkt_RawDataset', 'Dependencies');
if ~exist(dependencies_path, 'dir')
    error('Dependencies folder not found: %s', dependencies_path);
else
    fprintf('✓ Dependencies folder found\n');
end

% Check for essential MAT files
required_mat_files = {'C:\Users\lazya\OneDrive\Documents\sem 5\biomed\project\dataset\Dependencies\Dependencies\chanlocs_dsi24.mat', 'C:\Users\lazya\OneDrive\Documents\sem 5\biomed\project\dataset\Dependencies\Dependencies\Leaflet_Product_Descriptions.mat'};
for i = 1:length(required_mat_files)
    mat_file = fullfile(dependencies_path, required_mat_files{i});
    if ~exist(mat_file, 'file')
        error('Required file not found: %s', mat_file);
    else
        fprintf('✓ %s found\n', required_mat_files{i});
    end
end

% Check for RawData_Sample folder
rawdata_path = fullfile(base_path, 'NeuMa_RawDataset_UsageCode', 'NeuroMkt_RawDataset', 'RawData_Sample');
if ~exist(rawdata_path, 'dir')
    error('RawData_Sample folder not found: %s', rawdata_path);
else
    fprintf('✓ RawData_Sample folder found\n');
end

% Check for XDF files (S01.xdf to S43.xdf)
xdf_files_found = 0;
missing_subjects = [];

for subject_num = 1:43
    subject_id = sprintf('S%02d', subject_num);
    xdf_file = fullfile(rawdata_path, [subject_id, '.xdf']);
    if exist(xdf_file, 'file')
        xdf_files_found = xdf_files_found + 1;
    else
        missing_subjects = [missing_subjects; subject_num];
    end
end

fprintf('✓ Found %d/%d XDF files\n', xdf_files_found, 43);
if ~isempty(missing_subjects)
    fprintf('⚠ Missing XDF files for subjects: ');
    fprintf('S%02d ', missing_subjects);
    fprintf('\n');
end

%% ============================================================================
%% STEP 3: CHECK MATLAB TOOLBOXES
%% ============================================================================

fprintf('\n=== CHECKING REQUIRED MATLAB TOOLBOXES ===\n');

required_toolboxes = {
    'Signal Processing Toolbox', 'signal_toolbox';
    'Statistics and Machine Learning Toolbox', 'statistics_toolbox';
    'Curve Fitting Toolbox', 'curvefit_toolbox'
};

for i = 1:size(required_toolboxes, 1)
    try
        ver(required_toolboxes{i, 2});
        fprintf('✓ %s available\n', required_toolboxes{i, 1});
    catch
        fprintf('⚠ %s NOT available (some features may not work)\n', required_toolboxes{i, 1});
    end
end

fprintf('\n=== EXECUTION CHECKLIST ===\n');
fprintf('Before running the analysis pipeline, ensure:\n');
fprintf('1. ✓ All XDF files are in RawData_Sample folder\n');
fprintf('2. ✓ All dependencies are in Dependencies folder\n');
fprintf('3. ✓ MATLAB has enough memory (16GB+ RAM recommended)\n');
fprintf('4. ✓ At least 100GB free disk space for processed data\n');
fprintf('5. ✓ Stable power supply (processing can take several hours)\n');
fprintf('\n=== ESTIMATED PROCESSING TIMES ===\n');
fprintf('Phase 1 - Batch Processing (43 subjects): 2-4 hours\n');
fprintf('Phase 2 - Feature Extraction: 1-2 hours\n');
fprintf('Phase 3 - Machine Learning: 30-60 minutes\n');
fprintf('Total estimated time: 4-7 hours\n');
fprintf('\n(Times vary based on computer specifications)\n');
fprintf('\n=== EXECUTION SEQUENCE ===\n');
fprintf('Run these scripts IN ORDER:\n');
fprintf('\n1. run(''Batch_Process_All_43_Subjects.m'')\n');
fprintf('   - Processes all 43 XDF files\n');
fprintf('   - Applies preprocessing pipeline\n');
fprintf('   - Saves processed data\n');
fprintf('\n2. run(''Extract_Features_All_Subjects.m'')\n');
fprintf('   - Extracts 475+ features per EEG segment\n');
fprintf('   - Performs preliminary statistical analysis\n');
fprintf('   - Saves feature matrix\n');
fprintf('\n3. run(''ML_Classification_Analysis.m'')\n');
fprintf('   - Trains multiple machine learning models\n');
fprintf('   - Performs cross-validation\n');
fprintf('   - Generates performance reports\n');
fprintf('\n=== COMMON ISSUES AND SOLUTIONS ===\n');
fprintf('\nISSUE: "load_xdf not found"\n');
fprintf('SOLUTION: Ensure xdf-Matlab folder is in Dependencies and added to path\n');
fprintf('\nISSUE: "Out of memory" error\n');
fprintf('SOLUTION: Close other applications, increase virtual memory\n');
fprintf('\nISSUE: "EEG_preprocessing not found"\n');
fprintf('SOLUTION: Check that all custom functions are in Dependencies folder\n');
fprintf('\nISSUE: Processing stops at certain subject\n');
fprintf('SOLUTION: Check individual XDF file integrity, script will continue with remaining subjects\n');
fprintf('\n=== EXPECTED OUTPUT FILES ===\n');
fprintf('After successful completion, you will have:\n');
fprintf('\n1. AllSubjects_Processed_YYYYMMDD_HHMMSS.mat\n');
fprintf('   - Contains processed EEG/ET data for all subjects\n');
fprintf('   - Processing log with success/failure status\n');
fprintf('\n2. Extracted_Features_YYYYMMDD_HHMMSS.mat\n');
fprintf('   - Feature matrix (samples × features)\n');
fprintf('   - Labels (buy/no-buy decisions)\n');
fprintf('   - Statistical analysis results\n');
fprintf('\n3. ML_Results_YYYYMMDD_HHMMSS.mat\n');
fprintf('   - Trained machine learning models\n');
fprintf('   - Cross-validation results\n');
fprintf('   - Performance metrics\n');
fprintf('\n=== QUALITY CHECK CRITERIA ===\n');
fprintf('For successful analysis, expect:\n');
fprintf('\n• Data Processing Success Rate: >80%%\n');
fprintf('• Feature Extraction Success: >95%%\n');
fprintf('• Buy Rate in Dataset: 5-25%% (realistic for consumer studies)\n');
fprintf('• Cross-validation Accuracy: >65%% (literature benchmark)\n');
fprintf('• Test Accuracy: >60%% (accounting for overfitting)\n');
fprintf('\n=== READY TO START ANALYSIS ===\n');
if xdf_files_found >= 35  % At least 35 subjects for meaningful analysis
    fprintf('✅ SYSTEM READY - You can proceed with the analysis\n');
    fprintf('\nTo begin, run: run(''Batch_Process_All_43_Subjects.m'')\n');
    % Optionally start the first script automatically
    user_input = input('\nStart batch processing now? (y/n): ', 's');
    if strcmpi(user_input, 'y') || strcmpi(user_input, 'yes')
        fprintf('\nStarting batch processing...\n');
        run('Batch_Process_All_43_Subjects.m');
    end

else
    fprintf('⚠ WARNING: Only %d XDF files found\n', xdf_files_found);
    fprintf('Recommend having at least 35 subjects for reliable analysis\n');
    fprintf('You can still proceed, but results may be less robust\n');
end

fprintf('\n=== SETUP COMPLETE ===\n');
