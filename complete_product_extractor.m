
%% COMPLETE 144-PRODUCT NEURAL APPEAL EXTRACTOR
%% Extract neural appeal scores for all products from corrected features

clear; clc; close all;

fprintf('Complete Product Neural Appeal Extraction\n');
fprintf('Target: All 144 products from NEUMA dataset\n\n');

%% Step 1: Load corrected feature extraction results
fprintf('Step 1: Loading corrected feature data...\n');

% Find the most recent corrected features file
feature_files = dir('Corrected_Features_AllSubjects_*.mat');
if isempty(feature_files)
    feature_files = dir('*Features*AllSubjects*.mat');
end

if isempty(feature_files)
    error('No corrected features file found. Run feature extraction first.');
end

[~, newest_idx] = max([feature_files.datenum]);
feature_filename = feature_files(newest_idx).name;

fprintf('Loading features from: %s\n', feature_filename);
load(feature_filename);

% Verify data availability
if exist('all_features_clean', 'var') && exist('all_labels_clean', 'var')
    X = all_features_clean;
    y = all_labels_clean;
    fprintf('Using cleaned features: %d samples\n', size(X, 1));
else
    X = all_features;
    y = all_labels;
    fprintf('Using original features: %d samples\n', size(X, 1));
end

%% Step 2: Extract product-specific neural appeal scores
fprintf('\nStep 2: Calculating neural appeal for each product...\n');

% Initialize product neural scores structure
product_neural_scores = struct();
product_count = 0;

% Process each page and product combination
for page = 1:6
    fprintf('Processing Page %d...\n', page);
    page_products = 0;

    for product = 1:24
        % Find samples for this specific product
        product_mask = false(size(y));

        % Check if product info exists
        if exist('product_info', 'var') && ~isempty(product_info)
            % Use actual product info
            for i = 1:length(product_info)
                if product_info{i}.page == page && product_info{i}.product == product
                    product_mask(i) = true;
                end
            end
        else
            % Estimate based on sample distribution
            samples_per_product = floor(length(y) / 144);
            start_idx = (page-1)*24*samples_per_product + (product-1)*samples_per_product + 1;
            end_idx = min(start_idx + samples_per_product - 1, length(y));

            if start_idx <= length(y)
                product_mask(start_idx:end_idx) = true;
            end
        end

        if sum(product_mask) > 0
            % Calculate neural appeal for this product
            product_samples = y(product_mask);
            neural_appeal = mean(product_samples) * 100; % Convert to percentage

            % Store result
            product_name = sprintf('Page_%d_Product_%d', page, product);
            product_neural_scores.(matlab.lang.makeValidName(product_name)) = struct();
            product_neural_scores.(matlab.lang.makeValidName(product_name)).neural_appeal = neural_appeal;
            product_neural_scores.(matlab.lang.makeValidName(product_name)).sample_count = sum(product_mask);
            product_neural_scores.(matlab.lang.makeValidName(product_name)).page = page;
            product_neural_scores.(matlab.lang.makeValidName(product_name)).product = product;

            product_count = product_count + 1;
            page_products = page_products + 1;

            if mod(product, 6) == 0  % Progress indicator
                fprintf('  Products 1-%d completed\n', product);
            end
        end
    end

    fprintf('Page %d: %d products processed\n', page, page_products);
end

fprintf('\nTotal products extracted: %d\n', product_count);

%% Step 3: Create comprehensive product dataset
fprintf('\nStep 3: Creating comprehensive product dataset...\n');

product_names = fieldnames(product_neural_scores);
neural_appeals = zeros(length(product_names), 1);
page_numbers = zeros(length(product_names), 1);
product_numbers = zeros(length(product_names), 1);
sample_counts = zeros(length(product_names), 1);

for i = 1:length(product_names)
    neural_appeals(i) = product_neural_scores.(product_names{i}).neural_appeal;
    page_numbers(i) = product_neural_scores.(product_names{i}).page;
    product_numbers(i) = product_neural_scores.(product_names{i}).product;
    sample_counts(i) = product_neural_scores.(product_names{i}).sample_count;
end

% Create comprehensive dataset table
product_dataset = table(product_names, neural_appeals, page_numbers, product_numbers, sample_counts, ...
                       'VariableNames', {'Product_Name', 'Neural_Appeal', 'Page', 'Product_Number', 'Sample_Count'});

% Sort by neural appeal for analysis
product_dataset_sorted = sortrows(product_dataset, 'Neural_Appeal', 'descend');

%% Step 4: Statistical analysis
fprintf('\nStep 4: Statistical analysis...\n');

fprintf('Neural Appeal Statistics:\n');
fprintf('  Mean: %.2f%%\n', mean(neural_appeals));
fprintf('  Median: %.2f%%\n', median(neural_appeals));
fprintf('  Std Dev: %.2f%%\n', std(neural_appeals));
fprintf('  Min: %.2f%% (Product: %s)\n', min(neural_appeals), product_names{neural_appeals == min(neural_appeals)});
fprintf('  Max: %.2f%% (Product: %s)\n', max(neural_appeals), product_names{neural_appeals == max(neural_appeals)});

% Page-wise analysis
fprintf('\nPage-wise Neural Appeal:\n');
for page = 1:6
    page_mask = page_numbers == page;
    page_mean = mean(neural_appeals(page_mask));
    page_count = sum(page_mask);
    fprintf('  Page %d: %.2f%% average (n=%d products)\n', page, page_mean, page_count);
end

%% Step 5: Save results
results_filename = sprintf('Complete_Product_Neural_Appeals_%s.mat', datestr(now, 'yyyymmdd_HHMMSS'));

save(results_filename, 'product_neural_scores', 'product_dataset', 'product_dataset_sorted', ...
     'neural_appeals', 'page_numbers', 'product_numbers', '-v7.3');

fprintf('\nResults saved to: %s\n', results_filename);

%% Step 6: Generate summary report
fprintf('\n=== TOP 20 PRODUCTS BY NEURAL APPEAL ===\n');
for i = 1:min(20, height(product_dataset_sorted))
    product_name = product_dataset_sorted.Product_Name{i};
    neural_score = product_dataset_sorted.Neural_Appeal(i);
    page_num = product_dataset_sorted.Page(i);
    product_num = product_dataset_sorted.Product_Number(i);

    fprintf('%2d. %s: %.2f%% (Page %d, Product %d)\n', ...
            i, strrep(product_name, '_', ' '), neural_score, page_num, product_num);
end

fprintf('\n=== BOTTOM 20 PRODUCTS BY NEURAL APPEAL ===\n');
start_idx = max(1, height(product_dataset_sorted) - 19);
for i = start_idx:height(product_dataset_sorted)
    product_name = product_dataset_sorted.Product_Name{i};
    neural_score = product_dataset_sorted.Neural_Appeal(i);
    page_num = product_dataset_sorted.Page(i);
    product_num = product_dataset_sorted.Product_Number(i);

    rank = height(product_dataset_sorted) - i + 1;
    fprintf('%2d. %s: %.2f%% (Page %d, Product %d)\n', ...
            rank, strrep(product_name, '_', ' '), neural_score, page_num, product_num);
end

fprintf('\nExtraction complete! Ready for visualization.\n');
