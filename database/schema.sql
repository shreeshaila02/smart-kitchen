-- ==========================================================
-- SMART KITCHEN - MySQL Schema (smart_kitchen)
-- ==========================================================

CREATE DATABASE IF NOT EXISTS smart_kitchen
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE smart_kitchen;

-- 1. users
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(180) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. ingredients
CREATE TABLE IF NOT EXISTS ingredients (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL UNIQUE,
  canonical_name VARCHAR(120) NOT NULL,
  kannada_name VARCHAR(160) NULL,
  category VARCHAR(60) NOT NULL,
  default_unit VARCHAR(30) NOT NULL DEFAULT 'grams',
  estimated_price_inr FLOAT NOT NULL DEFAULT 20.0,
  price_basis_quantity FLOAT NOT NULL DEFAULT 100.0,
  price_basis_unit VARCHAR(30) NOT NULL DEFAULT 'grams',
  aliases_json JSON NULL,
  calories_per_100g FLOAT NULL DEFAULT 0.0,
  protein_per_100g FLOAT NULL DEFAULT 0.0,
  carbs_per_100g FLOAT NULL DEFAULT 0.0,
  fat_per_100g FLOAT NULL DEFAULT 0.0,
  fibre_per_100g FLOAT NULL DEFAULT 0.0,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_ingredients_canonical (canonical_name),
  INDEX ix_ingredients_category (category),
  INDEX ix_ingredients_kannada (kannada_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. recipes
CREATE TABLE IF NOT EXISTS recipes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(160) NOT NULL UNIQUE,
  kannada_name VARCHAR(200) NULL,
  slug VARCHAR(180) NOT NULL UNIQUE,
  description TEXT NOT NULL,
  kannada_description TEXT NULL,
  cuisine VARCHAR(80) NOT NULL,
  meal_type VARCHAR(60) NOT NULL,
  diet_type VARCHAR(40) NOT NULL,
  prep_time_minutes INT NOT NULL DEFAULT 15,
  cook_time_minutes INT NOT NULL DEFAULT 20,
  difficulty VARCHAR(30) NOT NULL DEFAULT 'Medium',
  default_servings INT NOT NULL DEFAULT 2,
  image_url VARCHAR(500) NULL,
  estimated_cost_inr FLOAT NOT NULL DEFAULT 80.0,
  calories_per_serving FLOAT NOT NULL DEFAULT 280.0,
  protein_g FLOAT NOT NULL DEFAULT 8.0,
  carbs_g FLOAT NOT NULL DEFAULT 42.0,
  fat_g FLOAT NOT NULL DEFAULT 8.0,
  fibre_g FLOAT NOT NULL DEFAULT 5.0,
  popularity_score INT NOT NULL DEFAULT 80,
  is_healthy TINYINT(1) NOT NULL DEFAULT 0,
  is_budget_friendly TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_recipes_cuisine (cuisine),
  INDEX ix_recipes_meal_type (meal_type),
  INDEX ix_recipes_diet_type (diet_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. recipe_ingredients
CREATE TABLE IF NOT EXISTS recipe_ingredients (
  id INT AUTO_INCREMENT PRIMARY KEY,
  recipe_id INT NOT NULL,
  ingredient_id INT NOT NULL,
  quantity FLOAT NOT NULL,
  unit VARCHAR(30) NOT NULL,
  is_optional TINYINT(1) NOT NULL DEFAULT 0,
  is_essential TINYINT(1) NOT NULL DEFAULT 1,
  notes VARCHAR(200) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_recipe_ingredient (recipe_id, ingredient_id),
  INDEX ix_recipe_ingredients_recipe_id (recipe_id),
  CONSTRAINT fk_ri_recipe FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE,
  CONSTRAINT fk_ri_ingredient FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. cooking_instructions
CREATE TABLE IF NOT EXISTS cooking_instructions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  recipe_id INT NOT NULL,
  step_number INT NOT NULL,
  instruction_text TEXT NOT NULL,
  kannada_instruction TEXT NULL,
  duration_minutes INT NULL DEFAULT 5,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_recipe_step (recipe_id, step_number),
  CONSTRAINT fk_ci_recipe FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. ingredient_inventory
CREATE TABLE IF NOT EXISTS ingredient_inventory (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  ingredient_id INT NULL,
  ingredient_name VARCHAR(120) NOT NULL,
  category VARCHAR(60) NOT NULL DEFAULT 'Other',
  quantity FLOAT NULL,
  unit VARCHAR(30) NULL DEFAULT 'grams',
  purchase_date DATE NULL,
  expiry_date DATE NULL,
  notes VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_inventory_user (user_id),
  INDEX ix_inventory_user_expiry (user_id, expiry_date),
  CONSTRAINT fk_inv_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_inv_ingredient FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. favourite_recipes
CREATE TABLE IF NOT EXISTS favourite_recipes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  recipe_id INT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_favourite_recipe (user_id, recipe_id),
  INDEX ix_fav_user (user_id),
  CONSTRAINT fk_fav_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_fav_recipe FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. shopping_lists
CREATE TABLE IF NOT EXISTS shopping_lists (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  name VARCHAR(120) NOT NULL DEFAULT 'My Kitchen Shopping List',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_sl_user (user_id),
  CONSTRAINT fk_sl_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. shopping_list_items
CREATE TABLE IF NOT EXISTS shopping_list_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  shopping_list_id INT NOT NULL,
  ingredient_id INT NULL,
  ingredient_name VARCHAR(120) NOT NULL,
  quantity FLOAT NOT NULL DEFAULT 1.0,
  unit VARCHAR(30) NOT NULL DEFAULT 'pieces',
  estimated_price_inr FLOAT NOT NULL DEFAULT 20.0,
  is_purchased TINYINT(1) NOT NULL DEFAULT 0,
  source_recipe_id INT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX ix_sli_list (shopping_list_id),
  CONSTRAINT fk_sli_list FOREIGN KEY (shopping_list_id) REFERENCES shopping_lists(id) ON DELETE CASCADE,
  CONSTRAINT fk_sli_ingredient FOREIGN KEY (ingredient_id) REFERENCES ingredients(id) ON DELETE SET NULL,
  CONSTRAINT fk_sli_recipe FOREIGN KEY (source_recipe_id) REFERENCES recipes(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. meal_plans
CREATE TABLE IF NOT EXISTS meal_plans (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  day_of_week VARCHAR(20) NOT NULL,
  meal_slot VARCHAR(20) NOT NULL,
  recipe_id INT NOT NULL,
  servings INT NOT NULL DEFAULT 2,
  notes VARCHAR(255) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_day_meal (user_id, day_of_week, meal_slot),
  INDEX ix_mp_user (user_id),
  CONSTRAINT fk_mp_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_mp_recipe FOREIGN KEY (recipe_id) REFERENCES recipes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. user_preferences
CREATE TABLE IF NOT EXISTS user_preferences (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  language VARCHAR(10) NOT NULL DEFAULT 'en',
  dietary_preference VARCHAR(40) NOT NULL DEFAULT 'All',
  preferred_cuisines_json JSON NULL,
  max_budget_inr FLOAT NULL,
  default_servings INT NOT NULL DEFAULT 2,
  recent_searches_json JSON NULL,
  recent_viewed_recipes_json JSON NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  UNIQUE KEY uq_user_preferences_user (user_id),
  CONSTRAINT fk_pref_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
