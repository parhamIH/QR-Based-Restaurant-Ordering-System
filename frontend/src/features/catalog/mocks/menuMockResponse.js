// Temporary API-shaped data for frontend development.

export const mockMenuResponse = {
  categories: [
    {
      id: 1,
      name: 'کباب',
      slug: 'kebab',
      icon: 'utensils',
      is_active: true,
    },
    {
      id: 2,
      name: 'غذای اصلی',
      slug: 'main-food',
      icon: 'pizza',
      is_active: true,
    },
    {
      id: 3,
      name: 'نوشیدنی',
      slug: 'drinks',
      icon: 'coffee',
      is_active: true,
    },
    {
      id: 4,
      name: 'سالاد',
      slug: 'salads',
      icon: 'salad',
      is_active: true,
    },
  ],

  items: [
    {
      id: 101,
      name: 'چلو جوجه کباب',
      description: 'جوجه کباب زعفرانی همراه با برنج ایرانی',
      category_id: 1,
      price: 285000,
      image_url: null,
      is_available: true,
      addons: [
        {
          id: 201,
          name: 'پنیر اضافه',
          price: 30000,
          is_available: true,
        },
        {
          id: 202,
          name: 'قارچ اضافه',
          price: 25000,
          is_available: true,
        },
        {
          id: 203,
          name: 'سس مخصوص',
          price: 15000,
          is_available: true,
        },
      ],
    },
    {
      id: 102,
      name: 'چلو کباب کوبیده',
      description: 'دو سیخ کباب کوبیده همراه با برنج',
      category_id: 1,
      price: 320000,
      image_url: null,
      is_available: true,
      addons: [
        {
          id: 204,
          name: 'سیخ کباب اضافه',
          price: 150000,
          is_available: true,
        },
      ],
    },
    {
      id: 103,
      name: 'زرشک پلو با مرغ',
      description: 'زرشک پلو با مرغ و زعفران',
      category_id: 2,
      price: 250000,
      image_url: null,
      is_available: true,
      addons: [],
    },
    {
      id: 104,
      name: 'سالاد فصل',
      description: 'ترکیبی از سبزیجات تازه روز',
      category_id: 4,
      price: 95000,
      image_url: null,
      is_available: true,
      addons: [],
    },
  ],
}