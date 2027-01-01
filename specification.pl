

% specification(Class, CPU, RAM, Storage, GPU).


% 1. Basic Laptop

specification(
    basic,
    'Entry-level CPU',
    '8 GB',
    '256 GB SSD',
    'Integrated graphics'
).


% 2. Balanced Laptop

specification(
    balanced,
    'Mid-range CPU',
    '16 GB',
    '512 GB SSD',
    'Integrated graphics for general use'
).

% 3. Portable Laptop

specification(
    portable,
    'Energy-efficient CPU',
    '8-16 GB',
    '256-512 GB SSD',
    'Integrated graphics for general use'
).


% 4. Business Laptop

specification(
    business,
    'Mid-range or higher CPU',
    '16 GB',
    '512 GB SSD',
    'Integrated graphics for office use'
).


% 5. Creator Laptop

specification(
    creator,
    'Performance-oriented CPU',
    '16-32 GB',
    '512 GB SSD or more',
    'Dedicated GPU for demanding creative workloads'
).


% 6. Gaming Laptop

specification(
    gaming,
    'Gaming-oriented performance CPU',
    '16 GB or more',
    '512 GB SSD or more',
    'Dedicated gaming GPU'
).