ALL_UPGRADES = [
    # id: Mã định danh để code xử lý trong main.py
    # name: Tên hiển thị trên tiêu đề thẻ bài
    # desc: Mô tả công dụng trên thân thẻ bài
    # unique: False cho phép cộng dồn nhiều lần, True chỉ cho phép chọn 1 lần duy nhất
    {'id': 'hp', 'name': 'Vigor', 'desc': 'Tăng 30 Máu tối đa và Hồi đầy máu', 'unique': False},
    {'id': 'spd', 'name': 'Agility', 'desc': 'Tăng 15% Tốc độ chạy', 'unique': False},
    {'id': 'dmg', 'name': 'Heavy Caliber', 'desc': 'Súng bắn đau hơn (+15 Dame)', 'unique': False},
    {'id': 'fire', 'name': 'Quick Draw', 'desc': 'Tốc độ bắn súng nhanh hơn', 'unique': False},
    {'id': 'melee_dmg', 'name': 'Sharpen Blade', 'desc': 'Dao chém đau hơn (+30 Dame)', 'unique': False},
    {'id': 'melee_rad', 'name': 'Long Sword', 'desc': 'Tầm chém dao xa hơn', 'unique': False},
    {'id': 'pierce', 'name': 'Piercing Rounds', 'desc': 'Đạn xuyên thấu mục tiêu đầu tiên', 'unique': True},
    {'id': 'bounce', 'name': 'Bouncy Bullets', 'desc': 'Đạn nảy tường tối đa 3 lần', 'unique': True},
    {'id': 'multi', 'name': 'Multishot', 'desc': 'Súng bắn đạn chùm 3 hướng', 'unique': True},
    {'id': 'whirl', 'name': 'Whirlwind', 'desc': 'Tuyệt kỹ Chém xoay 360 độ', 'unique': True},
]