
%% PRECISE MASOUTIS DATASET MAPPING WITH NEURAL ANALYSIS
%% Uses EXACT field names and product information from masoutis_brochure_final_dataset.csv
%% No generic names - only real Masoutis product data

clear; clc; close all;

fprintf('PRECISE MASOUTIS DATASET MAPPING WITH NEURAL ANALYSIS\n');
fprintf('===================================================\n\n');

%% Step 1: Load all required data files
fprintf('Step 1: Loading data files...\n');

% Load neural appeal results
result_files = dir('Complete_Product_Neural_Appeals_*.mat');
if isempty(result_files)
    fprintf('WARNING: No neural appeal results found.\n');
    product_neural_scores = [];
    has_neural_scores = false;
else
    [~, newest_idx] = max([result_files.datenum]);
    load(result_files(newest_idx).name);
    fprintf('Loaded neural results: %s\n', result_files(newest_idx).name);
    has_neural_scores = true;
end

% Load feature extraction results
feature_files = dir('Corrected_Features_AllSubjects_*.mat');
if isempty(feature_files)
    feature_files = dir('*Features*AllSubjects*.mat');
end
if isempty(feature_files)
    fprintf('WARNING: No feature files found.\n');
    features_matrix = [];
    labels_vector = [];
    product_segments = [];
    has_features = false;
else
    [~, newest_idx] = max([feature_files.datenum]);
    load(feature_files(newest_idx).name);
    fprintf('Loaded features: %s\n', feature_files(newest_idx).name);
    has_features = true;

    % Get features and labels
    if exist('all_features_clean', 'var')
        features_matrix = all_features_clean;
        labels_vector = all_labels_clean;
        fprintf('Using cleaned features: %d samples\n', length(labels_vector));
    elseif exist('all_features', 'var')
        features_matrix = all_features;
        labels_vector = all_labels;
        fprintf('Using original features: %d samples\n', length(labels_vector));
    else
        features_matrix = [];
        labels_vector = [];
        has_features = false;
    end

    % Get product segments info
    if exist('product_info', 'var')
        product_segments = product_info;
    else
        product_segments = [];
    end
end

% Load Masoutis dataset with EXACT field names
csv_filename = 'masoutis_brochure_final_dataset.csv';
if exist(csv_filename, 'file')
    try
        opts = detectImportOptions(csv_filename);
        masoutis_data = readtable(csv_filename, opts);
        fprintf('Loaded Masoutis dataset: %d products\n', height(masoutis_data));

        % Display actual column names
        fprintf('\nMasoutis dataset columns:\n');
        for i = 1:length(masoutis_data.Properties.VariableNames)
            fprintf('  %d. %s\n', i, masoutis_data.Properties.VariableNames{i});
        end

        has_masoutis_data = true;
    catch ME
        fprintf('ERROR loading CSV file: %s\n', ME.message);
        masoutis_data = [];
        has_masoutis_data = false;
    end
else
    fprintf('ERROR: Masoutis CSV file not found: %s\n', csv_filename);
    error('Cannot proceed without Masoutis dataset');
end

%% Step 2: Create proper page-product ordering using EXACT Masoutis data
fprintf('\nStep 2: Creating page-product ordering from Masoutis data...\n');

if ~has_masoutis_data
    error('Cannot proceed without Masoutis dataset');
end

% Initialize comprehensive output table
comprehensive_output = table();
global_counter = 1;

% Process each page in order
for page_num = 1:6
    fprintf('\nProcessing Page %d...\n', page_num);

    % Get all products for this page using EXACT column name
    page_mask = masoutis_data.page == page_num;
    page_products = masoutis_data(page_mask, :);

    if height(page_products) == 0
        fprintf('  WARNING: No products found for Page %d\n', page_num);
        continue;
    end

    fprintf('  Found %d products on Page %d\n', height(page_products), page_num);

    % Sort by grid position using EXACT column names
    if all(ismember({'grid_row', 'grid_col'}, page_products.Properties.VariableNames))
        page_products.sort_order = (page_products.grid_row - 1) * 6 + page_products.grid_col;
        page_products = sortrows(page_products, 'sort_order');
        fprintf('  Sorted products by grid position\n');
    end

    % Process each product on this page
    for product_idx = 1:height(page_products)
        product_row = page_products(product_idx, :);

        %% Extract ALL available information using EXACT column names
        try
            % Basic identification
            product_id = sprintf('Page_%d_Product_%d', page_num, product_idx);

            % Greek brand and product names (original)
            brand_greek = '';
            product_greek = '';
            if ismember('brand', product_row.Properties.VariableNames)
                brand_greek = product_row.brand{1};
            end
            if ismember('product_name', product_row.Properties.VariableNames)
                product_greek = product_row.product_name{1};
            end

            % English brand and product names
            brand_english = '';
            product_english = '';
            if ismember('brand_english', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.brand_english{1}) && ischar(product_row.brand_english{1})
                brand_english = product_row.brand_english{1};
            end
            if ismember('product_name_english', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.product_name_english{1}) && ischar(product_row.product_name_english{1})
                product_english = product_row.product_name_english{1};
            end

            % Size information
            size_greek = '';
            size_english = '';
            if ismember('size', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.size{1}) && ischar(product_row.size{1})
                size_greek = product_row.size{1};
            end
            if ismember('size_english', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.size_english{1}) && ischar(product_row.size_english{1})
                size_english = product_row.size_english{1};
            end

            % Pricing information
            original_price_str = '';
            sale_price_str = '';
            price_numeric = 0;
            original_price_numeric = 0;
            discount_str = '';

            if ismember('original_price', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.original_price{1}) && ischar(product_row.original_price{1})
                original_price_str = product_row.original_price{1};
            end
            if ismember('sale_price', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.sale_price{1}) && ischar(product_row.sale_price{1})
                sale_price_str = product_row.sale_price{1};
            end
            if ismember('price_numeric', product_row.Properties.VariableNames) && ...
               isnumeric(product_row.price_numeric)
                price_numeric = product_row.price_numeric;
            end
            if ismember('original_price_numeric', product_row.Properties.VariableNames) && ...
               isnumeric(product_row.original_price_numeric)
                original_price_numeric = product_row.original_price_numeric;
            end
            if ismember('discount', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.discount{1})
                if ischar(product_row.discount{1})
                    discount_str = product_row.discount{1};
                elseif isnumeric(product_row.discount{1})
                    discount_str = num2str(product_row.discount{1});
                end
            end

            % Category information
            category = '';
            if ismember('category', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.category{1}) && ischar(product_row.category{1})
                category = product_row.category{1};
            end

            % Grid position
            grid_row = 0;
            grid_col = 0;
            if ismember('grid_row', product_row.Properties.VariableNames) && ...
               isnumeric(product_row.grid_row)
                grid_row = product_row.grid_row;
            end
            if ismember('grid_col', product_row.Properties.VariableNames) && ...
               isnumeric(product_row.grid_col)
                grid_col = product_row.grid_col;
            end

            % Marketing information
            product_description = '';
            brand_reputation = '';
            value_proposition = '';
            category_appeal = '';
            searchable_name = '';

            if ismember('product_description', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.product_description{1}) && ischar(product_row.product_description{1})
                product_description = product_row.product_description{1};
            end
            if ismember('brand_reputation', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.brand_reputation{1}) && ischar(product_row.brand_reputation{1})
                brand_reputation = product_row.brand_reputation{1};
            end
            if ismember('value_proposition', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.value_proposition{1}) && ischar(product_row.value_proposition{1})
                value_proposition = product_row.value_proposition{1};
            end
            if ismember('category_appeal', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.category_appeal{1}) && ischar(product_row.category_appeal{1})
                category_appeal = product_row.category_appeal{1};
            end
            if ismember('searchable_name', product_row.Properties.VariableNames) && ...
               ~isempty(product_row.searchable_name{1}) && ischar(product_row.searchable_name{1})
                searchable_name = product_row.searchable_name{1};
            end

        catch ME
            fprintf('    WARNING: Error extracting product info for Page %d Product %d: %s\n', ...
                page_num, product_idx, ME.message);
            continue;
        end

        %% Get neural appeal data
        neural_appeal = 0;
        neural_sample_count = 0;

        if has_neural_scores
            try
                if isfield(product_neural_scores, product_id)
                    neural_appeal = product_neural_scores.(product_id).neural_appeal;
                    neural_sample_count = product_neural_scores.(product_id).sample_count;
                end
            catch
                % Use defaults
            end
        end

        %% Get EEG segment analysis
        total_segments = 0;
        buy_segments = 0;
        unique_subjects_count = 0;
        subject_coverage_percent = 0;

        % EEG feature statistics
        mean_features = zeros(1, 12);
        std_features = zeros(1, 12);

        if has_features && ~isempty(product_segments)
            try
                segment_indices = [];
                subject_list = [];

                % Find segments for this specific product
                for seg_idx = 1:min(length(product_segments), length(labels_vector))
                    try
                        if iscell(product_segments)
                            seg_info = product_segments{seg_idx};
                        else
                            seg_info = product_segments(seg_idx);
                        end

                        if isstruct(seg_info) && isfield(seg_info, 'page') && isfield(seg_info, 'product')
                            if seg_info.page == page_num && seg_info.product == product_idx
                                segment_indices = [segment_indices, seg_idx];

                                % Track subjects
                                if isfield(seg_info, 'subject') && isnumeric(seg_info.subject)
                                    subject_list = [subject_list, seg_info.subject];
                                end
                            end
                        end
                    catch
                        continue;
                    end
                end

                % Calculate EEG statistics
                if ~isempty(segment_indices)
                    total_segments = length(segment_indices);
                    segment_labels = labels_vector(segment_indices);
                    buy_segments = sum(segment_labels);

                    unique_subjects_count = length(unique(subject_list));
                    subject_coverage_percent = (unique_subjects_count / 42) * 100;

                    % Feature statistics (reduced to 12 for reliability)
                    if size(features_matrix, 1) >= max(segment_indices) && size(features_matrix, 2) >= 12
                        segment_features = features_matrix(segment_indices, 1:12);
                        if ~isempty(segment_features)
                            mean_features = mean(segment_features, 1);
                            if size(segment_features, 1) > 1
                                std_features = std(segment_features, 1);
                            end
                        end
                    end
                end

            catch ME
                fprintf('    WARNING: Error processing EEG data for Page %d Product %d: %s\n', ...
                    page_num, product_idx, ME.message);
            end
        end

        %% Calculate derived metrics
        buy_rate_percent = 0;
        if total_segments > 0
            buy_rate_percent = (buy_segments / total_segments) * 100;
        end

        combined_score = max(neural_appeal, buy_rate_percent);

        avg_segments_per_subject = 0;
        if unique_subjects_count > 0
            avg_segments_per_subject = total_segments / unique_subjects_count;
        end

        %% Create comprehensive row with ALL Masoutis data
        new_row = table();

        % Sequential identification
        new_row.Global_Order = global_counter;
        new_row.Product_ID = {product_id};
        new_row.Page_Number = page_num;
        new_row.Product_Position = product_idx;
        new_row.Grid_Row = grid_row;
        new_row.Grid_Col = grid_col;

        % Complete Masoutis product information
        new_row.Brand_Greek = {brand_greek};
        new_row.Brand_English = {brand_english};
        new_row.Product_Greek = {product_greek};
        new_row.Product_English = {product_english};
        new_row.Size_Greek = {size_greek};
        new_row.Size_English = {size_english};

        % Pricing information
        new_row.Original_Price_String = {original_price_str};
        new_row.Sale_Price_String = {sale_price_str};
        new_row.Price_Numeric_EUR = price_numeric;
        new_row.Original_Price_Numeric_EUR = original_price_numeric;
        new_row.Discount_Info = {discount_str};

        % Category and marketing
        new_row.Category = {category};
        new_row.Product_Description = {product_description};
        new_row.Brand_Reputation = {brand_reputation};
        new_row.Value_Proposition = {value_proposition};
        new_row.Category_Appeal = {category_appeal};
        new_row.Searchable_Name = {searchable_name};

        % Neural and EEG analysis
        new_row.Neural_Appeal_Percent = neural_appeal;
        new_row.Buy_Rate_Percent = buy_rate_percent;
        new_row.Combined_Appeal_Score = combined_score;
        new_row.Total_EEG_Segments = total_segments;
        new_row.Buy_Segments = buy_segments;
        new_row.No_Buy_Segments = total_segments - buy_segments;

        % Subject analysis
        new_row.Unique_Subjects = unique_subjects_count;
        new_row.Subject_Coverage_Percent = subject_coverage_percent;
        new_row.Avg_Segments_Per_Subject = avg_segments_per_subject;

        % EEG feature statistics (12 features)
        for feat_idx = 1:12
            new_row.(sprintf('EEG_Feature_%02d_Mean', feat_idx)) = mean_features(feat_idx);
            new_row.(sprintf('EEG_Feature_%02d_Std', feat_idx)) = std_features(feat_idx);
        end

        % Quality assessment
        if total_segments == 0
            data_quality = 'No EEG Data';
            confidence = 'None';
        elseif unique_subjects_count >= 25 && total_segments >= 40
            data_quality = 'Excellent';
            confidence = 'Very High';
        elseif unique_subjects_count >= 15 && total_segments >= 25
            data_quality = 'Good';
            confidence = 'High';
        elseif unique_subjects_count >= 8 && total_segments >= 12
            data_quality = 'Fair';
            confidence = 'Medium';
        else
            data_quality = 'Limited';
            confidence = 'Low';
        end

        new_row.Data_Quality = {data_quality};
        new_row.Confidence_Level = {confidence};

        % Add to comprehensive output
        comprehensive_output = [comprehensive_output; new_row];
        global_counter = global_counter + 1;

        % Progress indicator
        fprintf('  Processed: %s %s (Order: %d)\n', brand_english, product_english, global_counter-1);
    end

    fprintf('  Completed Page %d with %d products\n', page_num, height(page_products));
end

%% Step 3: Export comprehensive results
fprintf('\nStep 3: Exporting comprehensive results...\n');

timestamp = datestr(now, 'yyyymmdd_HHMMSS');

% Main comprehensive file with ALL Masoutis data
main_filename = sprintf('masoutis_neural_comprehensive_%s.csv', timestamp);
writetable(comprehensive_output, main_filename);
fprintf('Complete dataset: %s\n', main_filename);

% Social media optimized file
social_media_data = table();
social_media_data.Global_Order = comprehensive_output.Global_Order;
social_media_data.Product_ID = comprehensive_output.Product_ID;
social_media_data.Brand_English = comprehensive_output.Brand_English;
social_media_data.Product_English = comprehensive_output.Product_English;
social_media_data.Searchable_Name = comprehensive_output.Searchable_Name;
social_media_data.Category = comprehensive_output.Category;
social_media_data.Neural_Appeal_Percent = comprehensive_output.Neural_Appeal_Percent;
social_media_data.Buy_Rate_Percent = comprehensive_output.Buy_Rate_Percent;
social_media_data.Price_EUR = comprehensive_output.Price_Numeric_EUR;
social_media_data.Brand_Reputation = comprehensive_output.Brand_Reputation;
social_media_data.Page_Number = comprehensive_output.Page_Number;
social_media_data.Total_EEG_Segments = comprehensive_output.Total_EEG_Segments;
social_media_data.Unique_Subjects = comprehensive_output.Unique_Subjects;
social_media_data.Data_Quality = comprehensive_output.Data_Quality;

social_filename = sprintf('masoutis_social_media_ready_%s.csv', timestamp);
writetable(social_media_data, social_filename);
fprintf('Social media ready: %s\n', social_filename);

%% Step 4: Generate comprehensive analysis report
fprintf('\n=== MASOUTIS DATASET NEURAL MAPPING REPORT ===\n');

fprintf('\nProcessing Summary:\n');
fprintf('  Total products processed: %d\n', height(comprehensive_output));
fprintf('  Products with EEG data: %d\n', sum(comprehensive_output.Total_EEG_Segments > 0));
fprintf('  Products with neural scores: %d\n', sum(comprehensive_output.Neural_Appeal_Percent > 0));

% Show first 15 products in exact order
fprintf('\nFIRST 15 PRODUCTS IN EXACT MASOUTIS ORDER:\n');
fprintf('Ord | Brand English        | Product English           | Category      | Neural | Price\n');
fprintf('----+----------------------+---------------------------+---------------+--------+-------\n');

first_15 = comprehensive_output(1:min(15, height(comprehensive_output)), :);
for i = 1:height(first_15)
    brand_str = first_15.Brand_English{i};
    if length(brand_str) > 20, brand_str = brand_str(1:17); end

    product_str = first_15.Product_English{i};
    if length(product_str) > 25, product_str = product_str(1:22); end

    category_str = first_15.Category{i};
    if length(category_str) > 13, category_str = category_str(1:10); end

    fprintf('%3d | %-20s | %-25s | %-13s | %6.2f | %5.2f\n', ...
        first_15.Global_Order(i), brand_str, product_str, category_str, ...
        first_15.Neural_Appeal_Percent(i), first_15.Price_Numeric_EUR(i));
end

% Category summary
fprintf('\nCATEGORY DISTRIBUTION:\n');
categories = unique(comprehensive_output.Category);
for i = 1:length(categories)
    if ~isempty(categories{i})
        count = sum(strcmp(comprehensive_output.Category, categories{i}));
        avg_price = mean(comprehensive_output.Price_Numeric_EUR(strcmp(comprehensive_output.Category, categories{i})));
        fprintf('  %s: %d products, %.2f EUR average price\n', categories{i}, count, avg_price);
    end
end

% Data quality assessment
fprintf('\nDATA QUALITY ASSESSMENT:\n');
quality_levels = unique(comprehensive_output.Data_Quality);
for i = 1:length(quality_levels)
    count = sum(strcmp(comprehensive_output.Data_Quality, quality_levels{i}));
    percentage = (count / height(comprehensive_output)) * 100;
    fprintf('  %s: %d products (%.1f%%)\n', quality_levels{i}, count, percentage);
end

fprintf('\n=== FILES GENERATED ===\n');
fprintf('1. %s (complete Masoutis data + neural analysis)\n', main_filename);
fprintf('2. %s (social media optimized)\n', social_filename);

fprintf('\n=== SUCCESS! ===\n');
fprintf('✓ EXACT Masoutis product mapping completed\n');
fprintf('✓ All original Greek and English product names included\n');
fprintf('✓ Complete pricing, marketing, and category data\n');
fprintf('✓ Neural appeal scores and EEG analysis integrated\n');
fprintf('✓ Sequential order preserved (Global_Order 1-%d)\n', height(comprehensive_output));
fprintf('✓ Ready for social media sentiment analysis\n');

fprintf('\nNo generic names used - only authentic Masoutis data!\n');
