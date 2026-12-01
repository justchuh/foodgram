from pathlib import Path
import urllib.request

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from PIL import Image, ImageDraw

from recipe.models import Ingredient, Recipe, RecipeIngredient, Tag

User = get_user_model()

USERS = [
    {
        "email": "author@test.ru",
        "username": "testuser",
        "first_name": "Тест",
        "last_name": "Тестов",
        "password": "TestPassword123",
        "avatar": "avatars/testuser.png",
        "avatar_url": "https://images.unsplash.com/photo-1535713875002-d1d0cf377fde?w=300&h=300&fit=crop&crop=faces&q=80",
    },
    {
        "email": "chef_ivan@test.ru",
        "username": "chef_ivan",
        "first_name": "Иван",
        "last_name": "Шефов",
        "password": "TestPassword123",
        "avatar": "avatars/chef_ivan.png",
        "avatar_url": "https://images.unsplash.com/photo-1577219491135-ce391730fb2c?w=300&h=300&fit=crop&crop=faces&q=80",
    },
    {
        "email": "anna_pastry@test.ru",
        "username": "anna_pastry",
        "first_name": "Анна",
        "last_name": "Сладкова",
        "password": "TestPassword123",
        "avatar": "avatars/anna_pastry.png",
        "avatar_url": "https://images.unsplash.com/photo-1544005313-94ddf0286df2?w=300&h=300&fit=crop&crop=faces&q=80",
    },
    {
        "email": "dmitry_cook@test.ru",
        "username": "dmitry_cook",
        "first_name": "Дмитрий",
        "last_name": "Быстров",
        "password": "TestPassword123",
        "avatar": "avatars/dmitry_cook.png",
        "avatar_url": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=300&h=300&fit=crop&crop=faces&q=80",
    },
    {
        "email": "elena_fit@test.ru",
        "username": "elena_fit",
        "first_name": "Елена",
        "last_name": "Зеленая",
        "password": "TestPassword123",
        "avatar": "avatars/elena_fit.png",
        "avatar_url": "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=300&h=300&fit=crop&crop=faces&q=80",
    },
]

TAGS = [
    ("Завтрак", "breakfast"),
    ("Обед", "lunch"),
    ("Ужин", "dinner"),
]

PLACEHOLDER_COLORS = {
    "borscht": ("#fff0f0", "#c0392b"),
    "syrniki": ("#fffdf0", "#f39c12"),
    "pancakes_ru": ("#fff9e6", "#e67e22"),
    "caesar": ("#f4fbf0", "#27ae60"),
    "plov": ("#fff8eb", "#d35400"),
    "sharlotka": ("#fffbe6", "#f1c40f"),
    "shakshuka": ("#fff0eb", "#e74c3c"),
    "greek_salad": ("#f0faf4", "#2ecc71"),
    "draniki": ("#faf7e8", "#bdc3c7"),
    "chicken_soup": ("#fffde6", "#f39c12"),
    "carbonara": ("#fffbf0", "#f1c40f"),
    "solyanka": ("#fff2ed", "#d35400"),
    "olivier": ("#f4faf0", "#16a085"),
    "oatmeal_berries": ("#fffdf0", "#e67e22"),
    "pumpkin_soup": ("#fff5e6", "#e67e22"),
    "salmon_steak": ("#fff0ed", "#e74c3c"),
    "beef_stroganoff": ("#f9f3eb", "#795548"),
    "pizza": ("#fff2e6", "#e74c3c"),
    "goulash": ("#fff1eb", "#c0392b"),
    "cutlets": ("#f7f2ed", "#8d6e63"),
    "lasagna": ("#fff3e6", "#d35400"),
    "mushroom_soup": ("#f9f7f4", "#7f8c8d"),
    "bolognese": ("#fff1eb", "#c0392b"),
    "trout": ("#f0f7f9", "#3498db"),
    "oladi": ("#fffbe8", "#f39c12"),
    "casserole": ("#fffef2", "#f1c40f"),
    "vinegret": ("#fbeff5", "#8e44ad"),
    "pancakes": ("#fff8e8", "#e67e22"),
    "ragout": ("#f4f9f0", "#27ae60"),
    "bruschetta": ("#fff3ed", "#e74c3c"),
    "fish_soup": ("#f0f8ff", "#2980b9"),
    "vegetable_omlet": ("#fffde6", "#f39c12"),
}

RECIPES = [
    {
        "name": "Борщ классический",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Сварить наваристый говяжий бульон (1.5 часа).\n"
            "2. Нарезать свеклу соломкой, тушить с томатной пастой.\n"
            "3. Морковь и лук пассеровать на растительном масле.\n"
            "4. В кипящий бульон добавить картофель, через 10 минут — капусту.\n"
            "5. За 5 минут до готовности ввести тушеную свеклу и зажарку.\n"
            "6. Добавить измельченный чеснок, соль, дать настояться 20 минут."
        ),
        "cooking_time": 90,
        "image": "recipes_image/borscht.png",
        "image_url": "https://images.unsplash.com/photo-1547592166-23ac45744acd?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("говядина", 500),
            ("свекла", 200),
            ("капуста белокочанная", 300),
            ("картофель", 300),
            ("морковь", 100),
            ("лук репчатый", 100),
            ("томатная паста", 50),
            ("чеснок", 15),
            ("подсолнечное масло", 30),
            ("соль", 10),
        ),
    },
    {
        "name": "Сырники творожные",
        "author_email": "anna_pastry@test.ru",
        "text": (
            "1. Творог перетереть вилкой или блендером.\n"
            "2. Добавить яйца, сахар и муку, тщательно перемешать.\n"
            "3. Сформировать круглые сырники, обвалять в муке.\n"
            "4. Обжарить на сковороде с двух сторон до золотистой корочки.\n"
            "5. Подавать со сметаной и вареньем."
        ),
        "cooking_time": 25,
        "image": "recipes_image/syrniki.png",
        "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("творог", 400),
            ("яйца куриные", 100),
            ("пшеничная мука", 60),
            ("сахар", 40),
            ("подсолнечное масло", 30),
            ("сметана", 100),
        ),
    },
    {
        "name": "Блины на молоке",
        "author_email": "anna_pastry@test.ru",
        "text": (
            "1. Взбить яйца с сахаром и солью.\n"
            "2. Влить половину молока, всыпать муку, перемешать венчиком.\n"
            "3. Добавить оставшееся молоко и подсолнечное масло.\n"
            "4. Выпекать на раскаленной сковороде с двух сторон до румяности.\n"
            "5. Смазать горячие блины сливочным маслом."
        ),
        "cooking_time": 35,
        "image": "recipes_image/pancakes_ru.png",
        "image_url": "https://images.unsplash.com/photo-1528207776546-365bb710ee93?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("молоко", 500),
            ("пшеничная мука", 200),
            ("яйца куриные", 100),
            ("сахар", 30),
            ("соль", 5),
            ("подсолнечное масло", 40),
            ("сливочное масло", 30),
        ),
    },
    {
        "name": "Салат Цезарь с курицей",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Куриное филе нарезать полосками, посолить и обжарить на оливковом масле.\n"
            "2. Листья салата романо промыть, обсушить и порвать руками.\n"
            "3. Помидоры черри разрезать пополам.\n"
            "4. Смешать соус из чеснока, масла и сыра.\n"
            "5. Выложить салат, курицу, томаты, посыпать тертым пармезаном."
        ),
        "cooking_time": 20,
        "image": "recipes_image/caesar.png",
        "image_url": "https://images.unsplash.com/photo-1550304943-4f24f54ddde9?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("куриное филе", 300),
            ("салат романо", 150),
            ("пармезан", 50),
            ("помидоры черри", 100),
            ("чеснок", 10),
            ("оливковое масло", 30),
        ),
    },
    {
        "name": "Плов с говядиной",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Говядину нарезать кубиками и обжарить в казане до корочки.\n"
            "2. Добавить нарезанный лук и соломку моркови, обжарить (зирвак).\n"
            "3. Залить водой, тушить 30 минут.\n"
            "4. Рис промыть до прозрачной воды, выложить ровным слоем сверху.\n"
            "5. Воткнуть головку чеснока, закрыть крышкой и варить до готовности."
        ),
        "cooking_time": 75,
        "image": "recipes_image/plov.png",
        "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("говядина", 500),
            ("рис", 400),
            ("морковь", 400),
            ("лук репчатый", 300),
            ("чеснок", 30),
            ("подсолнечное масло", 100),
            ("соль", 15),
        ),
    },
    {
        "name": "Шарлотка с яблоками",
        "author_email": "anna_pastry@test.ru",
        "text": (
            "1. Яблоки очистить от сердцевины и нарезать дольками.\n"
            "2. Яйца взбить с сахаром в пышную пену (7 минут).\n"
            "3. Аккуратно ввести просеянную муку.\n"
            "4. Форму смазать сливочным маслом, выложить яблоки, залить тестом.\n"
            "5. Выпекать при 180°C около 40 минут."
        ),
        "cooking_time": 50,
        "image": "recipes_image/sharlotka.png",
        "image_url": "https://images.unsplash.com/photo-1568571780765-9276ac8b75a2?w=640&q=80",
        "tag_slugs": ("breakfast", "lunch"),
        "ingredients": (
            ("яблоки", 400),
            ("яйца куриные", 150),
            ("пшеничная мука", 150),
            ("сахар", 150),
            ("сливочное масло", 20),
        ),
    },
    {
        "name": "Шакшука с томатами",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Мелко нарезать лук, перец и чеснок, обжарить на оливковом масле.\n"
            "2. Добавить нарезанные помидоры, тушить соус 10 минут.\n"
            "3. Сделать ложкой углубления в соусе и разбить туда яйца.\n"
            "4. Готовить под крышкой на медленном огне до схватывания белка."
        ),
        "cooking_time": 20,
        "image": "recipes_image/shakshuka.png",
        "image_url": "https://images.unsplash.com/photo-1590412200988-a436970781fa?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("яйца куриные", 150),
            ("помидоры", 300),
            ("перец болгарский", 150),
            ("лук репчатый", 80),
            ("чеснок", 10),
            ("оливковое масло", 20),
            ("соль", 5),
        ),
    },
    {
        "name": "Греческий салат",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Помидоры и огурцы крупно нарезать.\n"
            "2. Лук нарезать тонкими перьями.\n"
            "3. Добавить маслины и кубики сыра фета.\n"
            "4. Полить оливковым маслом, аккуратно перемешать перед подачей."
        ),
        "cooking_time": 15,
        "image": "recipes_image/greek_salad.png",
        "image_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("помидоры", 200),
            ("огурцы", 200),
            ("фета", 150),
            ("маслины", 80),
            ("лук красный", 50),
            ("оливковое масло", 30),
        ),
    },
    {
        "name": "Драники картофельные",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Картофель и лук натереть на мелкой терке, отжать сок.\n"
            "2. Добавить яйцо, муку и соль, перемешать.\n"
            "3. Выкладывать ложкой на раскаленную сковороду с маслом.\n"
            "4. Обжаривать до золотистой корочки с двух сторон."
        ),
        "cooking_time": 30,
        "image": "recipes_image/draniki.png",
        "image_url": "https://images.unsplash.com/photo-1596797038530-2c107229654b?w=640&q=80",
        "tag_slugs": ("breakfast", "lunch"),
        "ingredients": (
            ("картофель", 600),
            ("лук репчатый", 100),
            ("яйца куриные", 50),
            ("пшеничная мука", 30),
            ("подсолнечное масло", 50),
            ("соль", 5),
        ),
    },
    {
        "name": "Куриный суп с лапшой",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Сварить куриный бульон с добавлением соли.\n"
            "2. Нарезать картофель кубиками, морковь соломкой, лук кубиками.\n"
            "3. Опустить овощи в бульон и варить 15 минут.\n"
            "4. Добавить яичную лапшу и варить еще 5 минут.\n"
            "5. Посыпать свежим укропом перед подачей."
        ),
        "cooking_time": 45,
        "image": "recipes_image/chicken_soup.png",
        "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?w=640&q=80",
        "tag_slugs": ("lunch",),
        "ingredients": (
            ("курица", 500),
            ("лапша", 100),
            ("картофель", 250),
            ("морковь", 80),
            ("лук репчатый", 80),
            ("укроп", 15),
            ("соль", 10),
        ),
    },
    {
        "name": "Паста Карбонара",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Отварить макароны в подсоленной воде аль-денте.\n"
            "2. Бекон нарезать полосками и обжарить до хруста.\n"
            "3. Смешать сливки, желтки и тертый пармезан.\n"
            "4. Соединить горячую пасту с беконом и сливочным соусом, быстро перемешать."
        ),
        "cooking_time": 20,
        "image": "recipes_image/carbonara.png",
        "image_url": "https://images.unsplash.com/photo-1612874742237-6526221588e3?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("макароны", 250),
            ("бекон", 150),
            ("сливки", 100),
            ("пармезан", 50),
            ("яйца куриные", 50),
            ("соль", 5),
        ),
    },
    {
        "name": "Солянка сборная мясная",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Сварить мясной бульон из говядины.\n"
            "2. Нарезать соломкой мясо, колбасу и сосиски.\n"
            "3. Огурцы припустить с томатной пастой и луком.\n"
            "4. Соединить всё в кипящем бульоне, варить 10 минут.\n"
            "5. Подавать с маслинами, долькой лимона и зеленью."
        ),
        "cooking_time": 60,
        "image": "recipes_image/solyanka.png",
        "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("говядина", 300),
            ("колбаса вареная", 150),
            ("сосиски", 150),
            ("огурцы соленые", 150),
            ("лук репчатый", 100),
            ("томатная паста", 40),
            ("маслины", 50),
            ("лимоны", 50),
        ),
    },
    {
        "name": "Оливье классический",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Отварить картофель, морковь и яйца, остудить и очистить.\n"
            "2. Нарезать все ингредиенты аккуратными одинаковыми кубиками.\n"
            "3. Добавить зеленый горошек и соленые огурцы.\n"
            "4. Заправить майонезом и аккуратно перемешать."
        ),
        "cooking_time": 40,
        "image": "recipes_image/olivier.png",
        "image_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("картофель", 300),
            ("морковь", 150),
            ("колбаса вареная", 250),
            ("огурцы соленые", 150),
            ("горошек зеленый консервированный", 200),
            ("яйца куриные", 150),
            ("майонез", 150),
        ),
    },
    {
        "name": "Овсяная каша с ягодами",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Довести молоко до кипения.\n"
            "2. Всыпать овсяные хлопья, сахар и щепотку соли.\n"
            "3. Варить на медленном огне 7-10 минут, помешивая.\n"
            "4. Добавить сливочное масло, накрыть крышкой на 5 минут.\n"
            "5. Украсить свежими ягодами при подаче."
        ),
        "cooking_time": 15,
        "image": "recipes_image/oatmeal_berries.png",
        "image_url": "https://images.unsplash.com/photo-1517673400267-0251440c45dc?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("овсяные хлопья", 100),
            ("молоко", 300),
            ("сливочное масло", 20),
            ("сахар", 15),
            ("ягоды", 50),
        ),
    },
    {
        "name": "Тыквенный крем-суп",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Нарезать тыкву, морковь и лук кусочками.\n"
            "2. Обжарить овощи на сливочном масле 5 минут, залить водой и сварить до мягкости.\n"
            "3. Пюрировать блендером до шелковистой текстуры.\n"
            "4. Влить теплые сливки, посолить и прогреть 2 минуты."
        ),
        "cooking_time": 35,
        "image": "recipes_image/pumpkin_soup.png",
        "image_url": "https://images.unsplash.com/photo-1476718406336-bb5a9690ee2a?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("тыква", 500),
            ("сливки", 150),
            ("морковь", 100),
            ("лук репчатый", 100),
            ("чеснок", 10),
            ("сливочное масло", 30),
            ("соль", 5),
        ),
    },
    {
        "name": "Стейк из лосося",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Стейк лосося сбрызнуть лимонным соком, оливковым маслом, посолить и поперчить.\n"
            "2. Добавить веточку розмарина.\n"
            "3. Обжарить на сковороде-гриль по 4-5 минут с каждой стороны до румяности.\n"
            "4. Подавать с долькой лимона."
        ),
        "cooking_time": 20,
        "image": "recipes_image/salmon_steak.png",
        "image_url": "https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=640&q=80",
        "tag_slugs": ("dinner",),
        "ingredients": (
            ("лосось", 400),
            ("лимоны", 50),
            ("оливковое масло", 20),
            ("розмарин", 5),
            ("соль", 5),
            ("перец черный молотый", 2),
        ),
    },
    {
        "name": "Бефстроганов с пюре",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Говядину нарезать тонкими брусочками поперек волокон.\n"
            "2. Быстро обжарить на сильном огне до корочки.\n"
            "3. Добавить лук, томатную пасту и сметану, тушить 20 минут.\n"
            "4. Картофель отварить, растолочь с маслом и молоком.\n"
            "5. Подавать бефстроганов с горячим пюре."
        ),
        "cooking_time": 45,
        "image": "recipes_image/beef_stroganoff.png",
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("говядина", 500),
            ("лук репчатый", 150),
            ("сметана", 150),
            ("томатная паста", 30),
            ("сливочное масло", 40),
            ("картофель", 500),
            ("молоко", 100),
        ),
    },
    {
        "name": "Пицца Маргарита",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Замесить тесто из муки, воды, дрожжей и масла, оставить на 1 час.\n"
            "2. Раскатать основу тонким кругом.\n"
            "3. Смазать соусом из протертых томатов.\n"
            "4. Выложить ломтики сыра моцарелла и свежий базилик.\n"
            "5. Выпекать при максимальной температуре 10-12 минут."
        ),
        "cooking_time": 30,
        "image": "recipes_image/pizza.png",
        "image_url": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("пшеничная мука", 250),
            ("вода", 150),
            ("дрожжи сухие", 5),
            ("помидоры", 200),
            ("моцарелла", 200),
            ("базилик свежий", 15),
            ("оливковое масло", 20),
        ),
    },
    {
        "name": "Гуляш из говядины",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Мясо нарезать кубиками, обжарить на масле до румяной корочки.\n"
            "2. Добавить измельченный лук, сладкий перец и томатную пасту.\n"
            "3. Залить водой, тушить под крышкой 50 минут.\n"
            "4. За 5 минут до конца добавить чеснок и соль."
        ),
        "cooking_time": 60,
        "image": "recipes_image/goulash.png",
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("говядина", 600),
            ("лук репчатый", 200),
            ("томатная паста", 50),
            ("перец болгарский", 150),
            ("подсолнечное масло", 30),
            ("чеснок", 10),
            ("соль", 10),
        ),
    },
    {
        "name": "Котлеты домашние",
        "author_email": "author@test.ru",
        "text": (
            "1. Хлеб замочить в молоке, отжать.\n"
            "2. Смешать говяжий и свиной фарш, лук, яйцо и хлеб.\n"
            "3. Посолить, вымесить фарш и отбить его.\n"
            "4. Сформировать котлеты, обжарить на сковороде с двух сторон."
        ),
        "cooking_time": 40,
        "image": "recipes_image/cutlets.png",
        "image_url": "https://images.unsplash.com/photo-1529042410759-befb1204b468?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("говяжий фарш", 300),
            ("свиной фарш", 300),
            ("лук репчатый", 100),
            ("хлеб белый", 100),
            ("молоко", 80),
            ("яйца куриные", 50),
            ("подсолнечное масло", 40),
        ),
    },
    {
        "name": "Лазанья Болоньезе",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Обжарить говяжий фарш с томатами и специями (соус Болоньезе).\n"
            "2. Приготовить соус Бешамель из масла, муки и молока.\n"
            "3. В форму выложить слоями: соус, листы пасты, фарш, моцарелла.\n"
            "4. Верх посыпать пармезаном, запекать 35 минут при 180°C."
        ),
        "cooking_time": 60,
        "image": "recipes_image/lasagna.png",
        "image_url": "https://images.unsplash.com/photo-1574894709920-11b28e7367e3?w=640&q=80",
        "tag_slugs": ("dinner",),
        "ingredients": (
            ("говяжий фарш", 500),
            ("помидоры", 300),
            ("молоко", 400),
            ("сливочное масло", 50),
            ("пшеничная мука", 40),
            ("пармезан", 100),
            ("моцарелла", 150),
            ("тесто макаронное для лазаньи", 200),
        ),
    },
    {
        "name": "Крем-суп из шампиньонов",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Шампиньоны и лук нарезать, обжарить на сливочном масле.\n"
            "2. Картофель отварить до готовности.\n"
            "3. Соединить грибы с картофелем, измельчить блендером.\n"
            "4. Влить сливки, посолить и довести до кипения."
        ),
        "cooking_time": 30,
        "image": "recipes_image/mushroom_soup.png",
        "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?w=640&q=80",
        "tag_slugs": ("lunch",),
        "ingredients": (
            ("шампиньоны", 400),
            ("картофель", 200),
            ("лук репчатый", 100),
            ("сливки", 150),
            ("сливочное масло", 30),
            ("соль", 5),
        ),
    },
    {
        "name": "Спагетти Болоньезе",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Обжарить говяжий фарш с луком, морковью и чесноком.\n"
            "2. Добавить протертые помидоры, тушить соус 25 минут.\n"
            "3. Отварить спагетти аль-денте.\n"
            "4. Выложить пасту на тарелку, сверху горячий соус и тертый пармезан."
        ),
        "cooking_time": 35,
        "image": "recipes_image/bolognese.png",
        "image_url": "https://images.unsplash.com/photo-1621996346565-e3d5d6281729?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("макароны", 300),
            ("говяжий фарш", 400),
            ("помидоры", 250),
            ("лук репчатый", 100),
            ("морковь", 80),
            ("чеснок", 10),
            ("пармезан", 50),
        ),
    },
    {
        "name": "Запеченная форель",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Форель выпотрошить, промыть и обсушить салфетками.\n"
            "2. Сделать надрезы, натереть солью, перцем и сливочным маслом.\n"
            "3. Внутрь положить ломтики лимона и веточки укропа.\n"
            "4. Запекать в фольге при 190°C около 25 минут."
        ),
        "cooking_time": 35,
        "image": "recipes_image/trout.png",
        "image_url": "https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=640&q=80",
        "tag_slugs": ("dinner",),
        "ingredients": (
            ("форель", 600),
            ("лимоны", 50),
            ("укроп", 20),
            ("сливочное масло", 30),
            ("соль", 5),
            ("перец черный молотый", 2),
        ),
    },
    {
        "name": "Оладьи на кефире",
        "author_email": "anna_pastry@test.ru",
        "text": (
            "1. Кефир слегка подогреть, добавить яйцо, сахар и соду.\n"
            "2. Всыпать муку, аккуратно перемешать густое тесто.\n"
            "3. Выкладывать столовой ложкой на сковороду с разогретым маслом.\n"
            "4. Жарить на среднем огне под крышкой до пышности."
        ),
        "cooking_time": 25,
        "image": "recipes_image/oladi.png",
        "image_url": "https://images.unsplash.com/photo-1528207776546-365bb710ee93?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("кефир", 300),
            ("пшеничная мука", 200),
            ("яйца куриные", 50),
            ("сахар", 30),
            ("сода", 3),
            ("подсолнечное масло", 50),
        ),
    },
    {
        "name": "Творожная запеканка",
        "author_email": "anna_pastry@test.ru",
        "text": (
            "1. Творог взбить с яйцами и сахаром.\n"
            "2. Добавить манку, сметану, дать постоять 10 минут.\n"
            "3. Вмешать промытый изюм.\n"
            "4. Форму смазать сливочным маслом, выложить творожную массу.\n"
            "5. Запекать при 180°C около 40 минут до золотистой корочки."
        ),
        "cooking_time": 50,
        "image": "recipes_image/casserole.png",
        "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("творог", 500),
            ("яйца куриные", 100),
            ("манная крупа", 50),
            ("сахар", 80),
            ("сметана", 50),
            ("сливочное масло", 20),
            ("изюм", 50),
        ),
    },
    {
        "name": "Винегрет овощной",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Отварить свеклу, картофель и морковь, остудить и нарезать кубиком.\n"
            "2. Нарезать соленые огурцы.\n"
            "3. Свеклу отдельно перемешать с маслом, чтобы не окрасить овощи.\n"
            "4. Соединить всё, добавить квашеную капусту и горошек."
        ),
        "cooking_time": 45,
        "image": "recipes_image/vinegret.png",
        "image_url": "https://images.unsplash.com/photo-1540420773420-3366772f4999?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("свекла", 200),
            ("картофель", 200),
            ("морковь", 150),
            ("огурцы соленые", 150),
            ("капуста квашеная", 100),
            ("горошек зеленый консервированный", 100),
            ("подсолнечное масло", 40),
        ),
    },
    {
        "name": "Панкейки пышные",
        "author_email": "anna_pastry@test.ru",
        "text": (
            "1. Смешать яйцо, сахар и теплое молоко.\n"
            "2. Добавить растопленное сливочное масло.\n"
            "3. Просеять муку с разрыхлителем, замесить тесто.\n"
            "4. Жарить на сухой антипригарной сковороде до пузырьков, перевернуть."
        ),
        "cooking_time": 20,
        "image": "recipes_image/pancakes.png",
        "image_url": "https://images.unsplash.com/photo-1528207776546-365bb710ee93?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("молоко", 250),
            ("пшеничная мука", 200),
            ("яйца куриные", 50),
            ("сахар", 40),
            ("сливочное масло", 40),
            ("разрыхлитель", 5),
        ),
    },
    {
        "name": "Рагу овощное",
        "author_email": "elena_fit@test.ru",
        "text": (
            "1. Кабачки, баклажаны и картофель нарезать средними кубиками.\n"
            "2. Лук и перец обжарить на сковороде.\n"
            "3. Добавить остальные овощи и тушить 25 минут под крышкой.\n"
            "4. В конце добавить измельченные помидоры и чеснок."
        ),
        "cooking_time": 40,
        "image": "recipes_image/ragout.png",
        "image_url": "https://images.unsplash.com/photo-1476718406336-bb5a9690ee2a?w=640&q=80",
        "tag_slugs": ("lunch", "dinner"),
        "ingredients": (
            ("кабачки", 300),
            ("баклажаны", 200),
            ("перец болгарский", 150),
            ("помидоры", 200),
            ("картофель", 200),
            ("лук репчатый", 100),
            ("чеснок", 10),
            ("подсолнечное масло", 30),
        ),
    },
    {
        "name": "Брускетта с томатами",
        "author_email": "dmitry_cook@test.ru",
        "text": (
            "1. Багет нарезать ломтиками и подсушить на сухой сковороде.\n"
            "2. Натереть хрустящий хлеб зубчиком чеснока.\n"
            "3. Помидоры мелко нарезать, смешать с базиликом, солью и маслом.\n"
            "4. Выложить томатную смесь на багет перед подачей."
        ),
        "cooking_time": 15,
        "image": "recipes_image/bruschetta.png",
        "image_url": "https://images.unsplash.com/photo-1572695157366-5e585ab2b69f?w=640&q=80",
        "tag_slugs": ("breakfast", "lunch"),
        "ingredients": (
            ("багет", 150),
            ("помидоры", 200),
            ("чеснок", 10),
            ("базилик свежий", 15),
            ("оливковое масло", 30),
            ("соль", 3),
        ),
    },
    {
        "name": "Уха рыбацкая",
        "author_email": "chef_ivan@test.ru",
        "text": (
            "1. Рыбу очистить, сварить бульон с луком и лавровым листом.\n"
            "2. Процедить бульон, добавить крупно нарезанный картофель и морковь.\n"
            "3. Варить 15 минут, затем вернуть кусочки рыбы.\n"
            "4. Добавить свежий укроп, дать настояться под крышкой."
        ),
        "cooking_time": 50,
        "image": "recipes_image/fish_soup.png",
        "image_url": "https://images.unsplash.com/photo-1547592180-85f173990554?w=640&q=80",
        "tag_slugs": ("lunch",),
        "ingredients": (
            ("рыба", 600),
            ("картофель", 300),
            ("морковь", 100),
            ("лук репчатый", 100),
            ("укроп", 20),
            ("лавровый лист", 2),
            ("соль", 10),
        ),
    },
    {
        "name": "Омлет с овощами",
        "author_email": "author@test.ru",
        "text": (
            "1. Помидоры и болгарский перец нарезать и слегка обжарить на масле.\n"
            "2. Яйца взбить с молоком и солью.\n"
            "3. Залить овощи яичной смесью.\n"
            "4. Готовить на медленном огне под крышкой, посыпать укропом."
        ),
        "cooking_time": 15,
        "image": "recipes_image/vegetable_omlet.png",
        "image_url": "https://images.unsplash.com/photo-1590412200988-a436970781fa?w=640&q=80",
        "tag_slugs": ("breakfast",),
        "ingredients": (
            ("яйца куриные", 150),
            ("молоко", 50),
            ("помидоры", 100),
            ("перец болгарский", 80),
            ("сливочное масло", 20),
            ("укроп", 10),
        ),
    },
]


class Command(BaseCommand):
    help = (
        "Создаёт тестовых пользователей с аватарками, 3 тега и 32 реалистичных рецепта "
        "с привязкой существующих ингредиентов и генерацией изображений."
    )

    def handle(self, *args, **options):
        users_map = self._get_or_create_users()
        tag_map = self._get_or_create_tags()
        self._get_or_create_recipes(users_map, tag_map)

        self.stdout.write(self.style.SUCCESS(
            "Наполнение базы успешно завершено!\n"
            f"  Создано/проверено пользователей: {len(users_map)}\n"
            f"  Теги: {', '.join(tag_map.keys())}\n"
            f"  Всего рецептов в пакете: {len(RECIPES)}\n"
        ))

    def _get_or_create_users(self):
        users_map = {}
        for user_data in USERS:
            user = User.objects.filter(email=user_data["email"]).first()
            if user is None:
                user = User.objects.create_user(
                    email=user_data["email"],
                    username=user_data["username"],
                    first_name=user_data["first_name"],
                    last_name=user_data["last_name"],
                    password=user_data["password"],
                )
                self.stdout.write(f"Создан пользователь: {user.email}\n")
            else:
                self.stdout.write(f"Найден пользователь: {user.email}\n")

            if user_data.get("avatar"):
                self._ensure_avatar(
                    user_data["avatar"],
                    user_data.get("avatar_url"),
                    user_data["username"],
                )
                if not user.avatar or user.avatar.name != user_data["avatar"]:
                    user.avatar = user_data["avatar"]
                    user.save(update_fields=["avatar"])
                    self.stdout.write(f"  [✓] Обновлен аватар: {user.email}\n")

            users_map[user_data["email"]] = user
        return users_map

    def _get_or_create_tags(self):
        tag_map = {}
        for name, slug in TAGS:
            tag, created = Tag.objects.get_or_create(
                slug=slug, defaults={"name": name}
            )
            if created:
                self.stdout.write(f"Создан тег: {name} ({slug})\n")
            tag_map[slug] = tag
        return tag_map

    def _get_or_create_recipes(self, users_map, tag_map):
        fallback_author = next(iter(users_map.values()))
        for spec in RECIPES:
            self._ensure_image(spec["image"], spec.get("image_url"))
            author = users_map.get(spec.get("author_email"), fallback_author)
            recipe = Recipe.objects.filter(name=spec["name"]).first()
            if recipe is None:
                recipe = Recipe.objects.create(
                    author=author,
                    name=spec["name"],
                    text=spec["text"],
                    cooking_time=spec["cooking_time"],
                    image=spec["image"],
                )
                self.stdout.write(
                    f"Создан рецепт: {spec['name']} ({author.username})\n")
            else:
                self.stdout.write(f"Рецепт уже существует: {spec['name']}\n")
                if not recipe.image or recipe.image.name != spec["image"]:
                    recipe.image = spec["image"]
                    recipe.save(update_fields=["image"])
                    self.stdout.write(
                        f"  [✓] Обновлено изображение рецепта: {spec['name']}\n")

            recipe.tags.set(
                [tag_map[slug] for slug in spec["tag_slugs"] if slug in tag_map]
            )

            self._attach_ingredients(recipe, spec["ingredients"])

    def _attach_ingredients(self, recipe, ingredients):
        for name, amount in ingredients:
            ingredient = Ingredient.objects.filter(name=name).first()
            if ingredient is None:
                raise CommandError(
                    f"Ингредиент '{name}' не найден в базе. "
                    "Убедитесь, что выполнен import_ingredients."
                )
            RecipeIngredient.objects.get_or_create(
                recipe=recipe,
                ingredients=ingredient,
                defaults={"amount": amount},
            )

    def _ensure_image(self, rel_path, image_url=None):
        dest = Path(settings.MEDIA_ROOT) / rel_path
        if dest.is_file():
            return
        dest.parent.mkdir(parents=True, exist_ok=True)

        if image_url:
            try:
                req = urllib.request.Request(
                    image_url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                )
                with urllib.request.urlopen(req, timeout=1.5) as resp:
                    if resp.status == 200:
                        dest.write_bytes(resp.read())
                        self.stdout.write(f"  [✓] Фото скачано: {dest.name}\n")
                        return
            except Exception:
                pass

        bg, accent = PLACEHOLDER_COLORS.get(
            Path(rel_path).stem, ("#fff6e5", "#e67e22")
        )
        img = Image.new("RGB", (640, 640), bg)
        draw = ImageDraw.Draw(img)
        draw.ellipse([140, 140, 500, 500], fill=accent)
        draw.ellipse([180, 180, 460, 460], fill="#ffffff")
        draw.ellipse([210, 210, 430, 430], fill=accent)
        img.save(dest)
        self.stdout.write(f"  [i] Сгенерирована карточка: {dest.name}\n")

    def _ensure_avatar(self, rel_path, avatar_url=None, username=""):
        dest = Path(settings.MEDIA_ROOT) / rel_path
        if dest.is_file():
            return
        dest.parent.mkdir(parents=True, exist_ok=True)

        if avatar_url:
            try:
                req = urllib.request.Request(
                    avatar_url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
                )
                with urllib.request.urlopen(req, timeout=1.5) as resp:
                    if resp.status == 200:
                        dest.write_bytes(resp.read())
                        self.stdout.write(
                            f"  [✓] Аватар скачан: {dest.name}\n")
                        return
            except Exception:
                pass

        palette = {
            "chef_ivan": ("#3498db", "#2980b9"),
            "anna_pastry": ("#e91e63", "#c2185b"),
            "dmitry_cook": ("#ff9800", "#f57c00"),
            "elena_fit": ("#4caf50", "#388e3c"),
            "testuser": ("#9c27b0", "#7b1fa2"),
        }
        stem = Path(rel_path).stem
        bg, accent = palette.get(stem, ("#607d8b", "#455a64"))
        img = Image.new("RGB", (300, 300), bg)
        draw = ImageDraw.Draw(img)
        draw.ellipse([40, 40, 260, 260], fill="#ffffff")
        draw.ellipse([110, 75, 190, 155], fill=accent)
        draw.chord([75, 160, 225, 280], start=0, end=180, fill=accent)
        img.save(dest)
        self.stdout.write(f"  [i] Сгенерирован аватар: {dest.name}\n")
