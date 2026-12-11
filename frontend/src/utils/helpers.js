export const SUPPORTED_UNITS = [
  'kilograms',
  'grams',
  'litres',
  'millilitres',
  'pieces',
  'cups',
  'tablespoons',
  'teaspoons',
];

export const INGREDIENT_CATEGORIES = [
  'Vegetables',
  'Fruits',
  'Grains',
  'Pulses',
  'Dairy',
  'Spices',
  'Meat',
  'Eggs',
  'Oils',
  'Other',
];

export const DAYS_OF_WEEK = [
  'Monday',
  'Tuesday',
  'Wednesday',
  'Thursday',
  'Friday',
  'Saturday',
  'Sunday',
];

export const MEAL_SLOTS = ['Breakfast', 'Lunch', 'Dinner'];

export const FALLBACK_RECIPE_IMAGE =
  'https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=80';

export function formatCurrency(amount) {
  const num = Number(amount || 0);
  return `₹${num.toFixed(0)}`;
}
