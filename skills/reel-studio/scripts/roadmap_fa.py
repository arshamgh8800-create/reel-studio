"""Persian (RTL) version of the 59-day roadmap -> media/plans/roadmap/roadmap_fa.html. Data comes from roadmap.py;
add the Persian of any new title to FA below. Usage: python3 roadmap_fa.py"""
import datetime as dt, html, os, re
import roadmap as R

SERIES_FA = {'ask': 'شما پرسیدید', 'race': 'مسابقه‌ی ذهن‌ها', 'lab': 'آزمایشگاه مغز', 'vs': 'رودررو', 'lu': 'پرونده‌های Lu',
             'rules': 'قانون‌ها', 'fable': 'حکایت', 'exp': 'آزمایش'}
FA = {
 'NEW TOPIC (pick from ideas.md / trends)': 'موضوع جدید (از ایده‌ها / ترندها)',
 'he posts Sun 13 Dec 03:00': 'انتشار یکشنبه ۱۳ دسامبر ۰۳:۰۰',
 'Instagram scheduled Mon 14 Dec 03:00': 'اینستاگرام، زمان‌بندی دوشنبه ۱۴ دسامبر ۰۳:۰۰',
 'Video 11: The wall (IG posted 12 Dec, YouTube 13 Dec 04:00)': 'ویدیو ۱۱: دیوار (اینستاگرام ۱۲ دسامبر، یوتیوب ۱۳ دسامبر ۰۴:۰۰)',
 'made 12 Dec, post Tue 15 Dec 03:00': 'ساخته شد ۱۲ دسامبر، انتشار سه‌شنبه ۱۵ دسامبر ۰۳:۰۰',
 'shock fact': 'فکت شوکه\u200cکننده',
 'cast story': 'داستان کاراکترها',
 "'you' moment": 'لحظه\u200cی «تو»',
 'the system': 'سیستم',
 'Video 10: Two wolves': 'ویدیو ۱۰: دو گرگ',
 'Video 11: The wall (wall-staring 30 min a day for 7 days)': 'ویدیو ۱۱: دیوار (روزی ۳۰ دقیقه خیره به دیوار، ۷ روز)',
 'Video 12: How to stop overthinking (answer to a comment, real clips)': 'ویدیو ۱۲: چطور اورتینک را متوقف کنیم (جواب کامنت، کلیپ واقعی)',
 'Video 13: Why your brain quits on day 3': 'ویدیو ۱۳: چرا مغزت روز ۳ جا می\u200cزند',
 'video answer to a viewer comment (one-off slot)': 'جواب ویدیویی به کامنت یک بیننده (یک\u200cباره)',
 'YouTube 13 Dec 04:00': 'یوتیوب ۱۳ دسامبر ۰۴:۰۰',
 'Instagram scheduled Mon 14 Dec 03:00; took the RACE slot, EP 3 -> Mon 21': 'اینستاگرام زمان\u200cبندی شده دوشنبه ۱۴ دسامبر ۰۳:۰۰؛ جای مسابقه را گرفت، قسمت ۳ ← دوشنبه ۲۱',
 'EP0 Day 0 of 66: How not to be a monkey (origin)': 'قسمت ۰، روز ۰ از ۶۶: چگونه میمون نباشیم (شروع)',
 "EP1 Days 1-3: the first 90 minutes [L2 Why you can't stop scrolling]": 'قسمت ۱، روز ۱ تا ۳: اولین ۹۰ دقیقه [چرا نمی\u200cتوانی اسکرول را ول کنی]',
 'EP2 Days 4-6: novelty is gone [L1 What 7 days of monk mode does to your brain]': 'قسمت ۲، روز ۴ تا ۶: هیجان اول تمام شد [۷ روز مانک مود با مغزت چه می\u200cکند]',
 'EP3 Days 7-10: week-1 numbers [L5 Cheap vs earned dopamine]': 'قسمت ۳، روز ۷ تا ۱۰: عددهای هفته\u200cی اول [دوپامین ارزان در برابر دوپامین کسب\u200cشده]',
 'EP4 Days 11-13: the dip [L8 Make your brain crave hard things]': 'قسمت ۴، روز ۱۱ تا ۱۳: افت [مغزت را عاشق کار سخت کن]',
 "EP5 Days 14-17: resolutions vs a 66-day test [L4 Why you'll quit on January 8]": 'قسمت ۵، روز ۱۴ تا ۱۷: تصمیم سال نو در برابر تست ۶۶ روزه [چرا ۸ ژانویه ول می\u200cکنی]',
 'EP6 Days 18-20: environment [L9 Stop adding habits, remove one]': 'قسمت ۶، روز ۱۸ تا ۲۰: محیط [عادت اضافه نکن، یکی را حذف کن]',
 'EP7 Days 21-24: the 21-day myth [L12 How to lock in for 90 days]': 'قسمت ۷، روز ۲۱ تا ۲۴: افسانه\u200cی ۲۱ روز [چطور ۹۰ روز لاک\u200cاین بمانی]',
 'EP8 Days 25-27: boredom [L13 Boredom is a superpower]': 'قسمت ۸، روز ۲۵ تا ۲۷: کسالت [کسالت یک ابرقدرت است]',
 'EP9 Days 28-31: first real channel results': 'قسمت ۹، روز ۲۸ تا ۳۱: اولین نتایج واقعی کانال',
 'EP10 Days 32-34: the missed day': 'قسمت ۱۰، روز ۳۲ تا ۳۴: روزی که از دست رفت',
 'EP11 Days 35-38: identity [L3 Become unrecognizable: the identity shift]': 'قسمت ۱۱، روز ۳۵ تا ۳۸: هویت [غیرقابل\u200cشناختن شو: تغییر هویت]',
 'EP12 Days 39-41: perfectionism comes back': 'قسمت ۱۲، روز ۳۹ تا ۴۱: کمال\u200cگرایی برمی\u200cگردد',
 'EP13 Days 42-45: the plateau [L11 The curse of discipline: every day looks the same]': 'قسمت ۱۳، روز ۴۲ تا ۴۵: سکون [نفرین انضباط: همه\u200cی روزها شبیه هم]',
 'EP14 Days 46-48: discipline under pressure': 'قسمت ۱۴، روز ۴۶ تا ۴۸: انضباط زیر فشار',
 'EP15 Days 49-52: energy and sleep [L10 Sleep and comfort erase your goals]': 'قسمت ۱۵، روز ۴۹ تا ۵۲: انرژی و خواب [خواب و راحتی هدف\u200cهایت را پاک می\u200cکنند]',
 '"I have to win" vs "I need to win"': '«باید ببرم» در برابر «لازمه ببرم»',
 '"N days of X", day by day': '«N روز انجام X»، روز به روز',
 '1 bad night = 1 lost day': '۱ شب بد = ۱ روز از دست رفته',
 '1 hour without a screen after waking, 21 days': '۲۱ روز، ساعت اول بعد از بیدار شدن بدون صفحه',
 '20 push-ups every day: day 1 to day 180': 'هر روز ۲۰ شنا: از روز ۱ تا روز ۱۸۰',
 '23 minutes lost': '۲۳ دقیقه‌ی از دست رفته',
 '2:30 to 47 seconds': 'از ۲ دقیقه و نیم به ۴۷ ثانیه',
 '365 Days. 365 Chances: one X a day': '۳۶۵ روز، ۳۶۵ فرصت: روزی یک ضربدر',
 '5 things to delete before 2027': '۵ چیزی که باید قبل از ۲۰۲۷ پاک کنی',
 'Become unrecognizable by 2027 (identity shift)': 'تا ۲۰۲۷ غیرقابل شناختن شو (تغییر هویت)',
 'Boring is the price': 'یکنواختی، بهای موفقیته',
 'Busy vs Productive': 'سرشلوغ در برابر پربازده',
 'Cheap dopamine vs earned dopamine': 'دوپامین ارزان در برابر دوپامین به‌دست‌آمده',
 'Day 1 of quitting porn: your brain': 'روز اول ترک پورن: مغزت چه می‌کند',
 'Day 1 vs day 90': 'روز ۱ در برابر روز ۹۰',
 'Day 14 is the wall': 'روز ۱۴ همان دیوار است',
 'Day 7: the flatline': 'روز ۷: بی‌حسی کامل',
 'Day 8 vs Day 48': 'روز ۸ در برابر روز ۴۸',
 'Dee stares at a wall': 'Dee به دیوار خیره می‌شود',
 "Dee's 100 identical days": '۱۰۰ روز یکسان Dee',
 "Dee's 3 rules": '۳ قانون Dee',
 "Dee's boring secret": 'راز خسته‌کننده‌ی Dee',
 "Dee's room: the night-before checklist": 'اتاق Dee: چک‌لیست شب قبل',
 'Do you need motivation to brush your teeth?': 'برای مسواک زدن انگیزه لازم داری؟',
 'Dopamine comes BEFORE the reward': 'دوپامین «قبل» از پاداش می‌آید',
 'EP 3 The Bar: who hangs on longest (+ Rage)': 'قسمت ۳ بارفیکس: کی بیشتر آویزان می‌ماند (+ خشم)',
 'EP 4 The Escape Room: who gets out first': 'قسمت ۴ اتاق فرار: کی اول بیرون می‌آید',
 'EP 5 Born Rich: he starts at the finish line': 'قسمت ۵ پولدارزاده: از خط پایان شروع می‌کند',
 'EP 6 The Mountain: who reaches the top': 'قسمت ۶ کوه: کی به قله می‌رسد',
 'EP 7 The Last One Awake (sleep vs scroll)': 'قسمت ۷ آخرین نفر بیدار (خواب در برابر اسکرول)',
 'EP 8 The 365-Day Rope': 'قسمت ۸ طناب ۳۶۵ روزه',
 'EP 9 Who Finishes the Book': 'قسمت ۹ کی کتاب را تمام می‌کند',
 'Earned-dopamine list': 'فهرست دوپامین به‌دست‌آمده',
 'Fix your whole life in 1 night': 'کل زندگی‌ات را در ۱ شب درست کن',
 'For the next 90 days, disappear': '۹۰ روز آینده غیب شو',
 'How Dee breaks the loop': 'Dee چطور حلقه را می‌شکند',
 'How to lock in: a 5-step protocol': 'چطور تمرکز کامل بگیری: پروتکل ۵ مرحله‌ای',
 'How to see progress': 'چطور پیشرفت را ببینی',
 'L1 What 7 Days of Monk Mode Actually Does to Your Brain': '۷ روز مانک مود واقعاً با مغزت چه می‌کند',
 'L10 The 2 Things That Quietly Erase Your Goals: Sleep and Comfort': '۲ چیزی که بی‌صدا هدف‌هایت را پاک می‌کنند: خواب و راحتی',
 'L11 The Curse of Discipline: Why Every Day Looks the Same': 'نفرین انضباط: چرا همه‌ی روزها شبیه هم‌اند',
 'L12 How to Lock In for 90 Days: The Full System': 'چطور ۹۰ روز تمرکز کامل بگیری: سیستم کامل',
 'L13 Boredom Is a Superpower: 30 Days Without Stimulation': 'بی‌حوصلگی یک ابرقدرت است: ۳۰ روز بدون محرک',
 "L14 Why Smart People Can't Focus Anymore (47 Seconds)": 'چرا آدم‌های باهوش دیگر نمی‌توانند تمرکز کنند (۴۷ ثانیه)',
 "L2 Why You Can't Stop Scrolling: Lu's 3 Tricks Explained": 'چرا نمی‌توانی اسکرول را تمام کنی: ۳ ترفند Lu',
 'L3 Become Unrecognizable by 2027: The Identity Shift': 'تا ۲۰۲۷ غیرقابل شناختن شو: تغییر هویت',
 "L4 Why You'll Quit on January 8 (and How Not To)": 'چرا ۸ ژانویه کنار می‌کشی (و چطور نکشی)',
 'L5 Cheap Dopamine vs Earned Dopamine: 30 Days to Rewire': 'دوپامین ارزان در برابر به‌دست‌آمده: ۳۰ روز برای بازسازی مغز',
 'L6 What Porn Does to Your Brain in 30 Days (the Science)': 'پورن در ۳۰ روز با مغزت چه می‌کند (علمی)',
 'L7 4 Minds, 365 Days: The MINDSET RACE Movie': '۴ ذهن، ۳۶۵ روز: فیلم مسابقه‌ی ذهن‌ها',
 'L8 The Psychology of Discipline: Make Your Brain Crave Hard Things': 'روانشناسی انضباط: کاری کن مغزت کار سخت را بخواهد',
 'L9 Stop Adding Habits: Remove One a Week for 8 Weeks': 'عادت اضافه نکن: ۸ هفته، هر هفته یکی را حذف کن',
 'Loud goals vs Quiet goals': 'هدف‌های پرسروصدا در برابر هدف‌های بی‌صدا',
 'Lu at 2 AM': 'Lu ساعت ۲ بامداد',
 'Lu lives in your bed (phone at night)': 'Lu در تختت زندگی می‌کند (گوشی در شب)',
 'Lu vs boredom: who wins': 'Lu در برابر بی‌حوصلگی: کی می‌برد',
 'Lu works for a company': 'Lu برای یک شرکت کار می‌کند',
 "Lu's 3 tricks (variable reward)": '۳ ترفند Lu (پاداش متغیر)',
 "Lu's cheap hits": 'لذت‌های ارزان Lu',
 "Lu's endless new": 'تازگی بی‌پایان Lu',
 "Lu's offer": 'پیشنهاد Lu',
 "Lu's slot machine: Mo quits on day 4": 'ماشین شانس Lu: Mo روز ۴ کنار می‌کشد',
 'Mo adds 10 habits': 'Mo ده عادت اضافه می‌کند',
 'Mo vs Dee on Jan 1': 'Mo در برابر Dee در ۱ ژانویه',
 'My 12 daily rules (day 59 checklist)': '۱۲ قانون روزانه‌ی من (چک‌لیست روز ۵۹)',
 "New Year's Eve: Lu's biggest night (the quiet advantage)": 'شب سال نو: بزرگ‌ترین شب Lu (برتری بی‌صدا)',
 'No sugar for 14 days': '۱۴ روز بدون قند',
 'Ob burns out': 'Ob می‌سوزد',
 'People chose the shock over silence': 'مردم شوک را به سکوت ترجیح دادند',
 'Perfectionist vs Action Taker': 'کمال‌گرا در برابر اهل عمل',
 'Phone in the kitchen for 30 nights': '۳۰ شب، گوشی در آشپزخانه',
 'Planner vs Starter': 'برنامه‌ریز در برابر شروع‌کننده',
 "Quitter's Day: why you quit TODAY": 'روز ول‌کردن: چرا «امروز» کنار می‌کشی',
 'Same 2 boys, 2 habit sets: 2027 vs 2032': '۲ پسر، ۲ دسته عادت: ۲۰۲۷ در برابر ۲۰۳۲',
 'Stop adding habits, remove 3': 'عادت اضافه نکن، ۳ تا حذف کن',
 'Subtraction beats addition': 'کم کردن از اضافه کردن بهتر است',
 'Tabs open in your head': 'تب‌های باز در ذهنت',
 'Talent vs Dee': 'استعداد در برابر Dee',
 'The 1 habit to remove first': 'اولین عادتی که باید حذف کنی',
 'The 1-line resolution': 'تصمیم سال نوی یک‌خطی',
 'The 1-sentence identity': 'هویت یک‌جمله‌ای',
 'The 2 things that erase your goals (sleep + comfort)': '۲ چیزی که هدف‌هایت را پاک می‌کنند (خواب + راحتی)',
 'The 20-second rule (friction)': 'قانون ۲۰ ثانیه (اصطکاک)',
 'The 2nd-Friday collapse': 'فروپاشی جمعه‌ی دوم',
 'The 3 sleep rules': '۳ قانون خواب',
 'The 3-step urge plan': 'برنامه‌ی ۳ مرحله‌ای برای وسوسه',
 'The 47-second attention span': 'تمرکز ۴۷ ثانیه‌ای',
 'The 8-week list': 'فهرست ۸ هفته‌ای',
 'The 90-day board': 'تابلوی ۹۰ روزه',
 'The Coolidge effect': 'اثر کولیج',
 'The boredom block': 'بلوک بی‌حوصلگی',
 'The boy who saved one brick a day': 'پسری که هر روز یک آجر کنار گذاشت',
 'The candle and the lighter': 'شمع و فندک',
 'The craving recipe': 'دستور ساختن اشتیاق',
 'The curse of discipline: every day looks the same': 'نفرین انضباط: همه‌ی روزها شبیه هم‌اند',
 'The default network': 'شبکه‌ی پیش‌فرض مغز',
 'The drop-off at day 21': 'ریزش روز ۲۱',
 'The empty gym on Jan 8': 'باشگاه خالی در ۸ ژانویه',
 'The farmer who checked the seed every hour': 'کشاورزی که هر ساعت بذر را چک می‌کرد',
 'The man who left on January 8': 'مردی که ۸ ژانویه رفت',
 'The river and the rock': 'رود و سنگ',
 'The seesaw': 'الاکلنگ',
 'The single-task hour': 'ساعت تک‌کاره',
 'The slot-machine refresh': 'رفرش ماشین شانسی',
 'The warm-bed trap': 'تله‌ی تخت گرم',
 'Video 9: Day 8 vs Day 48 + Video 10: Two wolves': 'ویدیو ۹: روز ۸ در برابر روز ۴۸ + ویدیو ۱۰: دو گرگ',
 'YT 01:46 + 18:27 (real, from the channel)': 'یوتیوب ۰۱:۴۶ و ۱۸:۲۷ (واقعی، از کانال)',
 'IG 12 Dec, YT 13 Dec 04:00': 'اینستاگرام ۱۲ دسامبر، یوتیوب ۱۳ دسامبر ۰۴:۰۰',
 'made; not on YouTube yet (YouTube = the rule, 13 Dec)': 'ساخته شده؛ هنوز در یوتیوب نیست (ملاک یوتیوب است)',
 'IG scheduled 03:00; YouTube: he confirms': 'اینستاگرام زمان‌بندی ۰۳:۰۰؛ یوتیوب: تأیید با خودش',
 '(no YouTube post this day)': '(این روز پستی در یوتیوب نبود)',
 'YT 04:00': 'یوتیوب ۰۴:۰۰',
 'Video 11: The wall (YT 13 Dec 04:00)': 'ویدیو ۱۱: دیوار (یوتیوب ۱۳ دسامبر ۰۴:۰۰)',
 'Video 1: The Winter Arc': 'ویدیو ۱: آرک زمستانی',
 'Video 11: The wall': 'ویدیو ۱۱: دیوار',
 'Video 2: Locked In': 'ویدیو ۲: قفل شو',
 'Video 8: The 4 types who never finish': 'ویدیو ۸: ۴ تیپی که هیچ\u200cوقت تمام نمی\u200cکنند',
 'Video 9: Perfectionist vs Action Taker': 'ویدیو ۹: کمال\u200cگرا در برابر اهل عمل',
 'posted 10 Dec': 'منتشر شد ۱۰ دسامبر',
 '03:00 = 7 PM New York': '۰۳:۰۰ = ۷ عصر نیویورک',
 'silent story, 03:00 = 7 PM New York': 'داستان بی‌گوینده، ۰۳:۰۰ = ۷ عصر نیویورک',
 'Video 10: Two wolves (the version nobody tells)': 'ویدیو ۱۰: دو گرگ (نسخه‌ای که کسی نمی‌گوید)',
 'Tired-day Mo vs tired-day Dee': 'روز خستگیِ مو در برابر روز خستگیِ دی',
 'Phone on the desk vs phone in the kitchen': 'گوشی روی میز در برابر گوشی در آشپزخانه',
 'The bridge built one plank a night': 'پلی که هر شب یک تخته ساخته شد',
 'EP 10 The Comeback Race': 'قسمت ۱۰: مسابقه\u200cی بازگشت',
 'The 66-day myth and truth': 'افسانه و حقیقت ۶۶ روز',
 'How Dee beats Lu without willpower': 'دی چطور بدون اراده لو را شکست می‌دهد',
 'The 3-rule morning': 'صبح با ۳ قانون',
 'Winter Arc: the last 30 days': 'آرک زمستانی: ۳۰ روز آخر',
 'Cold walk instead of the phone': 'پیاده‌روی در سرما به جای گوشی',
 'Video 9: Day 8 vs Day 48': 'ویدیو ۹: روز ۸ در برابر روز ۴۸',
 'Two wolves (the version nobody tells)': 'دو گرگ (روایتی که کسی نمی‌گوید)',
 'Video 1: The Winter Arc: 24 Days Left (posted)': 'ویدیو ۱: آرک زمستانی، ۲۴ روز مانده (منتشر شد)',
 'Video 2: Locked In: Your Next 6 Months (posted)': 'ویدیو ۲: لاکد این، ۶ ماه آینده‌ات (منتشر شد)',
 'Video 3: Motivation vs Discipline vs Obsession': 'ویدیو ۳: انگیزه در برابر انضباط در برابر وسواس',
 'Video 4: 7 Days in Monk Mode': 'ویدیو ۴: ۷ روز در مانک مود',
 'Video 5: MINDSET RACE EP 1 The Treasure': 'ویدیو ۵: مسابقه‌ی ذهن‌ها قسمت ۱، گنج',
 'Video 6: MINDSET RACE EP 2 The Fall': 'ویدیو ۶: مسابقه‌ی ذهن‌ها قسمت ۲، سقوط',
 'Video 7: Your 2027 Resolution Is Already Dead': 'ویدیو ۷: تصمیم سال نوی ۲۰۲۷ات همین الان مرده',
 'Video 8: The 4 types who never finish (psychology)': 'ویدیو ۸: ۴ تیپی که هیچ‌وقت تمام نمی‌کنند (روانشناسی)',
 'Wall-staring 30 min a day for 7 days': '۷ روز، روزی ۳۰ دقیقه خیره شدن به دیوار',
 'What to cut first': 'اول چه چیزی را حذف کنی',
 'When nothing seems to change': 'وقتی انگار هیچ چیز عوض نمی‌شود',
 'Who falls first': 'کی اول می‌افتد',
 'Who wins': 'کی می‌برد',
 'Who you say you are': 'کسی که می‌گویی هستی',
 'Why 2 AM scrolling feels good': 'چرا اسکرول ساعت ۲ بامداد لذت دارد',
 'Why hard feels good after day 21': 'چرا بعد از روز ۲۱ کار سخت حس خوبی دارد',
 'Why streaks break on day 7': 'چرا رکوردها روز ۷ می‌شکنند',
 'Why unfinished tasks haunt you (Zeigarnik)': 'چرا کارهای نیمه‌تمام ولت نمی‌کنند (زیگارنیک)',
 'Why you crave junk after a bad day': 'چرا بعد از یک روز بد هوس هله‌هوله می‌کنی',
 'Why your brain quits on day 3': 'چرا مغزت روز ۳ کنار می‌کشد',
 "You don't rise to your goals": 'تو به اندازه‌ی هدف‌هایت بالا نمی‌روی',
 'You reach for it 96 times a day': 'روزی ۹۶ بار دستت سمت گوشی می‌رود',
 'Your 11 PM self': 'خودِ ساعت ۱۱ شبت',
 'Your best ideas need empty time': 'بهترین ایده‌هایت به وقت خالی نیاز دارند',
 "Your resolution's real enemy": 'دشمن واقعی تصمیم سال نوی تو',
 'Your thumb moves before you decide': 'شستت قبل از تصمیم تو حرکت می‌کند',
 'lust / cheap dopamine': 'شهوت / دوپامین ارزان',
 'one image = one law of life': 'یک تصویر = یک قانون زندگی',
 'psychology explainer + real study': 'توضیح روانشناسی + مطالعه‌ی واقعی',
 'race / challenge, the 4 minds': 'مسابقه / چالش ۴ ذهن',
 'saveable list / protocol': 'فهرست / پروتکل قابل ذخیره',
 'split screen, Mo vs Dee': 'صفحه‌ی دوتکه، Mo در برابر Dee',
 'publish': 'آماده‌ی انتشار',
 'publish today 21:00, user 10 Dec': 'انتشار امروز ساعت ۲۱:۰۰ در همه‌ی پلتفرم‌ها',
 'timely: 1 Jan': 'مناسبتی: ۱ ژانویه',
 "timely: New Year's Eve": 'مناسبتی: شب سال نو',
 "timely: Quitter's Day (2nd Friday)": 'مناسبتی: روز ول‌کردن (جمعه‌ی دوم ژانویه)',
}
DIG = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
WD = ['دوشنبه', 'سه‌شنبه', 'چهارشنبه', 'پنجشنبه', 'جمعه', 'شنبه', 'یکشنبه']
MON = {12: 'دسامبر', 1: 'ژانویه', 2: 'فوریه'}
ICON = {'done': '✅', 'sched': '⏰', 'next': '▶', 'plan': '○'}

def fa(s):
    m = re.match(r'^EP(\d+) cut (\d+): (.*)$', s)
    if m and m.group(3) in FA: return f'قسمت {n(m.group(1))} · شورت {n(m.group(2))}: {FA[m.group(3)]}'
    m = re.match(r'^(Video \d+: .*?) \((IG only|YT .*|IG .*)\)$', s)
    if m and m.group(1) in FA:
        t = m.group(2).replace('IG only', 'فقط اینستاگرام').replace('YT', 'یوتیوب').replace('IG', 'اینستاگرام').replace('Dec', 'دسامبر')
        return f'{fa(m.group(1))} ({n(t)})'
    if s not in FA: raise SystemExit(f'missing Persian for: {s!r} (add it to FA in roadmap_fa.py)')
    return re.sub(r'\b(Lu|Mo|Dee|Ob)\b', '\u2068\\1\u2069', FA[s])  # isolate Latin names (RTL bidi)
def n(s): return str(s).translate(DIG)
def day(d, wd=True): return (WD[d.weekday()] + ' ' if wd else '') + n(d.day) + ' ' + MON[d.month]
def tm(t): return n(t)
def item(en):  # Persian title + the real (English) video title under it
    return f'<b>{html.escape(fa(en))}</b><span class="en" dir="ltr">{html.escape(en)}</span>'

def page():
    days = R.build(); e = html.escape
    sk = {v[0]: v for v in list(R.SERIES.values()) + list(R.EXTRA.values())}
    li = lambda s, t, extra='': f'<li class="{s}"><span class="i">{ICON[s]}</span><div>{t}{extra}</div></li>'
    tree = [f'<details open><summary><b>ساخته و منتشر شده</b><em>{n(len(R.DONE_POSTED))}</em></summary><ul>'] + [li('done', item(x)) for x in R.DONE_POSTED] + ['</ul></details>']
    tree.append(f'<details open><summary><span class="dot" style="background:#fff"></span><b>ویدیوهای بلند = سری ۶۶ روزه</b> <small>۱۶:۹، ۶ تا ۸ دقیقه</small><em>{n(len(R.LONG))}</em></summary><ul>')
    for d, t, s, cl in R.LONG:
        cuts = ''.join(f'<li>↲ {day(d + dt.timedelta(days=i + 1))} · شورت {n(i + 1)}: {e(fa(c))}</li>' for i, c in enumerate(cl))
        tree.append(li(s, f'<span class="d">{day(d)} · ساعت {tm(R.T_LONG[d.weekday()])}</span>' + item(t), f'<ul class="cuts">{cuts}</ul>'))
    tree.append('</ul></details>')
    for k, v in sk.items():
        items = [x for x in days if x['key'] == k]
        tree.append(f'<details><summary><span class="dot" style="background:{v[2]}"></span><b>{SERIES_FA[k]}</b> <small>{e(fa(v[3]))}</small><em>{n(len(items))}</em></summary><ul>')
        for x in items:
            note = f' <small class="n">{e(fa(x["note"]))}</small>' if x['note'] else ''
            tree.append(li(x['status'], f'<span class="d">{day(x["date"])}</span>' + item(x['title']) + note))
        tree.append('</ul></details>')
    cal = []
    for x in days:
        b = ''
        if x['long']: b += f'<span class="lg">ساعت {tm(R.T_LONG[x["date"].weekday()])} · ویدیوی بلند: {e(fa(x["long"][0]))}</span><br>'
        b += ''.join(f'<span class="ct">ساعت {tm(t)} · شورت {n(c.split(" cut ")[1].split(":")[0])} از {e(c.split()[0])}: {e(fa(c.split(": ", 1)[1]))}</span><br>' for t, c in (x['cut'] or []))
        cal.append(f'<tr class="{x["status"]}"><td>{day(x["date"])}</td><td><span class="dot" style="background:{sk[x["key"]][2]}"></span>'
                   f'{ICON[x["status"]]} <small>{SERIES_FA[x["key"]]}</small><br>{e(fa(x["title"]))}</td><td>{b}</td></tr>')
    n_done = sum(x['status'] == 'done' for x in days) + len(R.DONE_POSTED)
    return f"""<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voidmind_SRD - نقشه‌ی راه ۵۹ روزه</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/rastikerdar/vazirmatn@v33.003/Vazirmatn-font-face.css">
<style>
body{{margin:0;background:#0d0d10;color:#fafafa;font:15px/1.8 Vazirmatn,Tahoma,system-ui,sans-serif;
background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:32px 32px}}
main{{max-width:880px;margin:auto;padding:24px 16px 60px}} h1{{font-size:24px;margin:0}} h2{{font-size:17px;margin:30px 0 10px;color:#9a9aa2}}
.sub{{color:#b4b4bc;margin:6px 0 18px}} .kpi{{display:flex;gap:10px;flex-wrap:wrap}} .kpi div{{background:#18191e;border:1px solid #2c2d34;border-radius:14px;padding:8px 14px}}
.kpi b{{font-size:22px;display:block}} details{{background:#18191e;border:1px solid #2c2d34;border-radius:16px;margin:10px 0;padding:6px 14px}}
summary{{cursor:pointer;padding:6px 0;list-style:none}} summary em{{float:left;font-style:normal;color:#9a9aa2}} summary small{{color:#9a9aa2;margin-right:6px}}
ul{{list-style:none;margin:4px 0 8px;padding-right:18px;padding-left:0;border-right:2px solid #2c2d34}} li{{padding:4px 0;display:flex;gap:6px}} .i{{min-width:20px}}
li.done{{color:#9a9aa2}} li.next b{{color:#7fa8ff}} .cuts{{border:0;padding-right:4px;color:#b4b4bc;font-size:13px;display:block}} .cuts li{{display:block;padding:1px 0}}
.n{{color:#FFD60A}} .d{{display:block;color:#9a9aa2;font-size:13px}} .en{{display:block;color:#7c7c86;font-size:12px;text-align:right;font-family:Inter,system-ui,sans-serif}}
.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-left:8px}}
table{{width:100%;border-collapse:collapse;background:#18191e;border-radius:16px;overflow:hidden}} td{{padding:8px 10px;border-top:1px solid #2c2d34;vertical-align:top}}
td:first-child{{white-space:nowrap;color:#9a9aa2;width:96px}} td small{{color:#9a9aa2}} tr.next td{{background:#5082ff22}} tr.done td{{opacity:.6}}
.lg{{background:#5082FF;color:#fff;border-radius:8px;padding:1px 8px;font-weight:600;display:inline-block}} .ct{{color:#b4b4bc;font-size:13px}}
.rule{{background:#18191e;border:1px solid #2c2d34;border-radius:16px;padding:10px 16px}} .rule p{{margin:4px 0}}
</style></head><body><main>
<h1>Voidmind_SRD · نقشه‌ی راه ۵۹ روزه</h1>
<div class="sub">۱۰ دسامبر ۲۰۲۶ تا ۶ فوریه ۲۰۲۷ · همه‌ی ساعت‌ها به وقت استانبول · ✅ ساخته شده &nbsp; ▶ بعدی &nbsp; ○ برنامه‌ریزی شده</div>
<div class="kpi"><div><b>{n(n_done)}</b>ساخته شده</div><div><b>{n(R.DAYS)}</b>ریلز روزانه</div><div><b>{n(len(R.LONG))}</b>ویدیوی بلند</div><div><b>{n(4 * len(R.LONG))}</b>شورت از ویدیوی بلند</div><div><b>۷</b>سری</div></div>
<h2>ساعت‌های انتشار (استانبول ← نیویورک)</h2><div class="rule">
<p>🎬 <b>ویدیوی بلند:</b> یکشنبه ساعت ۱۸:۰۰ (۱۰ صبح نیویورک) و پنجشنبه ساعت ۲۲:۰۰ (۲ بعدازظهر نیویورک)</p>
<p>✂️ <b>۴ شورتِ بعد از هر ویدیوی بلند:</b> ۴ روز بعدش، هر روز ساعت ۱۶:۰۰ (۸ صبح). اگر یک روز دو شورت داشت، دومی ساعت ۲۱:۰۰</p>
<p>📱 <b>ریلز جدید روزانه:</b> ساعت ۰۳:۰۰ با زمان‌بندی (۷ شب نیویورک، اوج بازدید). اگر نشد: ساعت ۲۱:۰۰</p>
<p>🔢 <b>ترتیب ۴ شورت:</b> ۱ آمار شوکه‌کننده ← ۲ داستان شخصیت‌ها ← ۳ لحظه‌ی «این خودتی» ← ۴ سیستم و قانون‌ها. پیچش اصلی هیچ‌وقت در شورت نمی‌آید.</p>
<p>🗓️ <b>جدول هفتگی سری‌ها:</b> دوشنبه مسابقه‌ی ذهن‌ها · سه‌شنبه آزمایشگاه مغز · چهارشنبه رودررو · پنجشنبه پرونده‌های Lu · جمعه قانون‌ها · شنبه حکایت · یکشنبه آزمایش</p>
<p>⚠️ عنوان انگلیسیِ زیر هر مورد، عنوان واقعی ویدیو است (محتوا انگلیسی است).</p></div>
<h2>نمودار درختی (روی هر شاخه بزن)</h2>{''.join(tree)}
<h2>تقویم روز به روز</h2><table>{''.join(cal)}</table></main></body></html>"""

if __name__ == '__main__':
    out = os.path.join(R.ROOT, 'media/plans/roadmap/roadmap_fa.html')
    open(out, 'w', encoding='utf-8').write(page()); print('ok', out)
