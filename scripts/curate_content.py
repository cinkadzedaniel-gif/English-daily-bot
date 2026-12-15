"""Append a varied, reviewed-in-code question set while retaining legacy IDs."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def mc(prompt, answer, wrong1, wrong2, rule):
    return {"type":"multiple_choice","prompt":prompt,"options":[answer,wrong1,wrong2],"answer":answer,"prompt_uk":"Обери правильний варіант.","explanation_uk":f"{rule}\nПриклад: {answer if answer.endswith(('.', '?', '!')) else prompt.replace('___', answer)}"}

def tr(uk, answer, wrong1, wrong2, rule):
    return {"type":"translate_choice","prompt":f"Translate into English: «{uk}»","options":[answer,wrong1,wrong2],"answer":answer,"prompt_uk":"Обери точний переклад.","explanation_uk":f"{rule}\nПриклад: {answer}"}

def fb(prompt, answer, rule, accepted=None):
    return {"type":"fill_blank","prompt":prompt,"answer":answer,"accepted":accepted or [answer],"prompt_uk":"Впиши пропущене слово або слова.","explanation_uk":f"{rule}\nПриклад: {prompt.replace('___', answer)}"}

def build(uk, answer, rule):
    return {"type":"build_sentence","prompt":f"Склади англійське речення: «{uk}»","options":answer.split(),"answer":answer,"prompt_uk":"Розташуй плитки слів у правильному порядку.","explanation_uk":f"{rule}\nПриклад: {answer}"}

A1 = {
"greetings": [
 mc("Hello! My ___ is Olha.","name","age","city","My name is… — звичний спосіб назватися."),
 tr("Приємно познайомитися.","Nice to meet you.","Good night.","See you tomorrow.","Nice to meet you кажемо під час знайомства."),
 fb("Good ___!","morning","У ранковому привітанні кажемо Good morning."),
 build("Як справи сьогодні?","How are you today?","Запитання How are you? означає «Як справи?»."),
 mc("I am from Ukraine. ___ are you from?","Where","Who","When","Where питає про місце: Where are you from?"),
 tr("До побачення!","Goodbye!","Good morning!","Thank you!","Goodbye — нейтральне прощання."),
 fb("Nice to ___ you.","meet","Після Nice to в цій фразі вживаємо meet: Nice to meet you."),
 build("Це моя подруга Кейт.","This is my friend Kate.","This is представляє людину: This is my friend."),
 mc("How old are you?","I am ten years old.","I have ten years.","I am ten year.","Про вік англійською кажемо be + число + years old."),
 tr("Мене звати Данило.","My name is Danylo.","I am from Danylo.","My age is Danylo.","My name is… означає «Мене звати…»."),
],
"family": [
 mc("My mother's brother is my ___.","uncle","cousin","nephew","Uncle — брат мами або тата; cousin — двоюрідний брат чи сестра."),
 tr("У мене є два брати.","I have two brothers.","I am two brothers.","I has two brother.","I have означає «у мене є»; після two іменник має форму множини brothers."),
 fb("My father is a ___.","teacher","Професію називаємо з a/an: a teacher."),
 build("Мої дідусь і бабуся живуть у Києві.","My grandparents live in Kyiv.","Grandparents — дідусь і бабуся; з множиною my grandparents дієслово має форму live."),
 mc("My parents ___ at home.","are","is","am","Parents — множина, тому вживаємо are."),
 tr("Моя тітка має доньку.","My aunt has a daughter.","My aunt have a daughter.","My uncle has a sister.","З he/she/it у Present Simple have змінюється на has."),
 fb("This is my ___. Her name is Anna.","cousin","Cousin — двоюрідний брат або сестра; слово підходить для дівчини й хлопця."),
 build("Мого брата звати Марко.","My brother's name is Mark.","Щоб показати належність, додаємо 's: my brother's name — ім'я мого брата."),
 mc("My sister is ___ years old.","twelve","twelfth","twenties","Після is у віці вживаємо кількісний числівник: twelve years old."),
 tr("Мій дідусь добрий.","My grandfather is kind.","My grandmother are kind.","My grandfather kind is.","З одниною my grandfather потрібне is перед прикметником kind."),
],
"food": [
 mc("I have ___ apple.","an","a","some","Перед apple вживаємо an, бо слово починається з голосного звука."),
 tr("Я люблю чай без цукру.","I like tea without sugar.","I likes tea without sugar.","I like a tea without sugar.","З I дієслово має форму like; tea як напій зазвичай незлічуваний."),
 fb("Would you like ___ water?","some","У пропозиції some звучить природно; any теж можливе у відкритому запитанні.",["some","any"]),
 build("Ми снідаємо о восьмій.","We have breakfast at eight.","Have breakfast — усталене словосполучення «снідати»; час ставимо з at."),
 mc("She ___ coffee every morning.","drinks","drink","drinking","У Present Simple з she до дієслова додаємо -s: drinks."),
 tr("У холодильнику є молоко.","There is some milk in the fridge.","There are a milk in the fridge.","It has milk in the fridge.","Milk — незлічуваний іменник; кажемо some milk і There is."),
 fb("I don't like ___.","onions","Після don't вживаємо звичайну форму дієслова; onions — множина від onion."),
 build("Можна склянку води?","Can I have a glass of water?","Для прохання вживаємо Can I have…?; міру називаємо a glass of water."),
 mc("How ___ bananas do you want?","many","much","old","How many питаємо про кількість злічуваних предметів у множині."),
 tr("Вони обідають опівдні.","They have lunch at noon.","They has lunch at noon.","They eat a lunch at noon.","Have lunch — звичний вираз; з they вживаємо have."),
],
"home": [
 mc("There is a sofa ___ the living room.","in","on","under","In the living room означає «у вітальні»."),
 tr("Моя спальня поруч із ванною.","My bedroom is next to the bathroom.","My bedroom are next to the bathroom.","My bedroom is next the bathroom.","Next to означає «поруч із»; з одниною bedroom вживаємо is."),
 fb("The keys are ___ the table.","on","On the table означає, що ключі лежать на поверхні столу."),
 build("На кухні є великий стіл.","There is a big table in the kitchen.","Для однієї речі вживаємо There is; місце ставимо наприкінці."),
 mc("Are there two ___ in your bedroom?","windows","window","a window","Після two потрібен іменник у множині: windows."),
 tr("Кіт під стільцем.","The cat is under the chair.","The cat are under the chair.","The cat is between the chair.","Under означає «під»; з одниною the cat потрібне is."),
 fb("We have a small ___. We cook there.","kitchen","Kitchen — кухня; підказка We cook there описує місце для готування."),
 build("У нашому домі три ванні кімнати.","There are three bathrooms in our house.","Для кількох предметів вживаємо There are; після three іменник має множину."),
 mc("The lamp is ___ the desk; its base touches the surface.","on","between","behind","On the desk означає, що лампа стоїть на поверхні столу."),
 tr("Я прибираю свою кімнату щосуботи.","I clean my room every Saturday.","I cleans my room every Saturday.","I am clean my room every Saturday.","З I у Present Simple вживаємо clean без закінчення -s."),
],
"routine": [
 mc("I ___ up at seven on weekdays.","wake","wakes","waking","З I у Present Simple вживаємо wake без -s."),
 tr("Вона снідає о пів на восьму.","She has breakfast at half past seven.","She have breakfast at half past seven.","She is breakfast at half past seven.","З she вживаємо has; half past seven — 7:30."),
 fb("I brush my ___ every morning.","teeth","Teeth — множина від tooth; чистимо зуби: brush my teeth."),
 build("Ми лягаємо спати о десятій.","We go to bed at ten.","Go to bed — усталений вираз «лягати спати»; для часу вживаємо at."),
 mc("___ he walk to school every day?","Does","Do","Is","У запитанні Present Simple з he ставимо Does; основне дієслово лишається walk."),
 tr("Він не дивиться телевізор уранці.","He doesn't watch TV in the morning.","He don't watches TV in the morning.","He isn't watch TV in the morning.","З he заперечення утворюємо doesn't + початкова форма watch."),
 fb("It's half past ___.","six","Half past six означає половину на сьому, тобто 6:30."),
 build("Я завжди роблю домашнє завдання після школи.","I always do my homework after school.","З I вживаємо do; always зазвичай стоїть перед основним дієсловом."),
 mc("My dad ___ a shower in the morning.","takes","take","taking","У виразі take a shower з he/she/it додаємо -s: takes."),
 tr("Вони повертаються додому о п'ятій.","They come home at five.","They comes home at five.","They go to home at five.","Come home означає «повертатися додому»; перед home не ставимо to."),
],
"school": [
 mc("I ___ English on Monday.","study","studies","studying","З I у Present Simple вживаємо study без закінчення -s."),
 tr("Мій улюблений предмет — історія.","My favorite subject is history.","My favorite subject are history.","My favorite school is history.","Favorite subject означає «улюблений предмет»; subject в однині, тому is."),
 fb("Open your ___, please. We are reading.","books","Після your називаємо предмет; якщо читаємо, відкриваємо books."),
 build("Уранці в нас математика.","We have maths in the morning.","Have maths означає «мати урок математики»; частину дня називаємо in the morning."),
 mc("There are twenty ___ in our class.","students","student","a student","Після twenty потрібна форма множини students."),
 tr("Моя вчителька добре пояснює.","My teacher explains well.","My teacher explain well.","My teacher is explain well.","З my teacher (he/she/it) у Present Simple додаємо -s: explains."),
 fb("I write with a ___.","pen","Після a вживаємо іменник в однині: a pen."),
 build("Моя школа неподалік від мого дому.","My school is near my home.","З my school в однині вживаємо is; near означає «неподалік»."),
 mc("Can you spell your name?","Yes, I can.","Yes, I do.","Yes, I am.","На запитання з can відповідаємо can: Yes, I can."),
 tr("Ми граємо у дворі на перерві.","We play in the yard at break.","We plays in the yard at break.","We are play in the yard at break.","З we вживаємо play без -s; at break означає «на перерві»."),
],
"travel": [
 mc("I go to school ___ bus.","by","on","at","Перед видом транспорту зазвичай ставимо by: by bus."),
 tr("Де залізнична станція?","Where is the train station?","Where the train station is?","What is train station?","Where is…? — запитання про місце; у питанні is стоїть перед підметом."),
 fb("Turn ___ at the traffic lights.","left","Turn left означає «поверніть ліворуч»."),
 build("Ми їдемо в автобусі.","We are on the bus.","Для перебування в автобусі кажемо on the bus."),
 mc("I need a ticket ___ London.","to","at","by","To передає напрямок або пункт призначення: a ticket to London."),
 tr("Квиток коштує п'ять фунтів.","The ticket costs five pounds.","The ticket cost five pound.","The ticket is cost five pounds.","З одниною the ticket у Present Simple вживаємо costs."),
 fb("The bus stop is ___ the bank.","next to","Next to означає «поруч із»; це прийменниковий вираз із двох слів."),
 build("Потяг вирушає о дев'ятій.","The train leaves at nine o'clock.","Для розкладу вживаємо Present Simple; точний час ставимо з at."),
 mc("You can travel by ___.","car","foot","a bus","Кажемо by car, але on foot; після by не ставимо артикль."),
 tr("Де найближча аптека?","Where is the nearest pharmacy?","Where the nearest pharmacy?","What is nearest pharmacy?","Nearest означає «найближчий»; Where is? питає про місце."),
],
"weather": [
 mc("Take an umbrella. It's ___.","raining","rain","sunny","It's raining означає «йде дощ»; після is вживаємо дієслово з -ing."),
 tr("Яка сьогодні погода?","What's the weather like today?","How is weather today?","What weather today is?","What's the weather like? — звичне запитання про погоду."),
 fb("It's ___ today.","cold","Після It is можна поставити прикметник: It is cold."),
 build("Улітку сонячно.","It is sunny in summer.","Для погоди вживаємо it is + прикметник; пору року називаємо з in."),
 mc("Wear a coat. It's ___.","cold","hot","dry","Порада одягнути пальто підказує, що надворі cold."),
 tr("Улітку часто спекотно.","It is often hot in summer.","It often hot in summer.","There are often hot in summer.","Для погоди потрібен підмет it і дієслово is; often стоїть перед прикметником."),
 fb("There is a lot of ___ today.","wind","A lot of wind означає «багато вітру»; wind — незлічуваний іменник."),
 build("Зараз іде сніг.","It is snowing now.","Дію, що відбувається зараз, описуємо Present Continuous: is + snowing."),
 mc("Which season comes after spring?","summer","winter","autumn","Пори року йдуть так: spring, summer, autumn, winter."),
 tr("Візьми парасольку — зараз дощить.","Take an umbrella. It's raining now.","Take umbrella. It rain now.","Take a raincoat. It is sunny now.","Наказ починаємо з дієслова Take; поточну дію передаємо It's raining."),
],
"shopping": [
 mc("How ___ is this T-shirt?","much","many","old","How much питає про ціну."),
 tr("Скільки коштує ця сумка?","How much is this bag?","How many is this bag?","How much this bag costs?","Для запитання про ціну однієї речі: How much is…?"),
 fb("I'd like a ___ of bread.","loaf","Хліб часто купують буханцем: a loaf of bread."),
 build("Ці черевики замалі.","These shoes are too small.","З множиною these shoes вживаємо are; too small означає «надто малі»."),
 mc("What size do you need?","Medium, please.","Blue, please.","At the shop, please.","На запитання про розмір підходить Medium; blue називає колір."),
 tr("Можна приміряти цю куртку?","Can I try on this jacket?","Can I wear this jacket on?","Do I try this jacket?","Try on означає «приміряти»; у питанні прохання починаємо з Can I…?"),
 fb("The blue dress is ___ than the red one.","cheaper","У порівнянні короткого прикметника cheap додаємо -er: cheaper than."),
 build("Я шукаю нову сумку.","I am looking for a new bag.","Look for означає «шукати»; теперішню дію передає am looking."),
 mc("The apples are £2 ___ kilo.","a","an","at","У ціні за кілограм кажемо £2 a kilo."),
 tr("У вас є це в чорному кольорі?","Do you have this in black?","Are you have this in black?","Do you have this on black?","З you у Present Simple питаємо Do you have…?; колір вводимо з in."),
],
"free_time": [
 mc("I ___ football on Saturdays.","play","do","go","Зі спортивною грою football вживаємо play."),
 tr("Вона грає на піаніно.","She plays the piano.","She play piano.","She is play the piano.","З she в Present Simple додаємо -s: plays; з музичним інструментом вживаємо the."),
 fb("He likes ___ books.","reading","Після like можна вжити дієслово з -ing: likes reading."),
 build("Після школи ми ходимо плавати.","We go swimming after school.","Для заняття плаванням кажемо go swimming; after school — після школи."),
 mc("She ___ chess with her dad.","plays","play","does","З шахами, як із грою, вживаємо play; з she додаємо -s."),
 tr("Мої друзі люблять танцювати.","My friends like dancing.","My friends likes dancing.","My friends are like dancing.","Friends — множина, тому вживаємо like; після like підходить dancing."),
 fb("I can ___ a bike.","ride","Після can вживаємо початкову форму дієслова: can ride."),
 build("Давай подивимося фільм сьогодні ввечері.","Let's watch a film tonight.","Let's + дієслово без to пропонує зробити щось разом."),
 mc("What do you do in your free time?","I read comics.","I am twelve.","At five o'clock.","What do you do? питає про заняття; I read comics — відповідь про дозвілля."),
 tr("Він збирає моделі літаків.","He collects model planes.","He collect model plane.","He is collects model planes.","З he в Present Simple до collect додаємо -s: collects."),
],
}

A2 = {
"greetings": [
 mc("We ___ our new neighbours last weekend.","met","meet","meeting","Last weekend вказує на Past Simple; meet має неправильну форму met."),
 tr("Я вже надіслав їй повідомлення.","I've already sent her a message.","I already send her a message.","I've already send her a message.","Present Perfect утворюємо have/has + третя форма: have sent."),
 fb("Have you ever ___ to Scotland?","been","У Present Perfect після have вживаємо третю форму be — been."),
 build("Вона ще не відповіла на моє повідомлення.","She hasn't replied to my message yet.","Present Perfect з yet часто вживаємо, коли очікуємо на результат до тепер."),
 mc("How long ___ you lived here?","have","did","are","How long питає про тривалість, що триває донині: have you lived."),
 tr("Ми щойно приїхали.","We've just arrived.","We just arrive.","We are just arrived.","Just ставимо між have і третьою формою дієслова."),
 fb("I haven't ___ him since Monday.","seen","Після haven't потрібна третя форма see — seen."),
 build("Він працює тут із 2022 року.","He has worked here since 2022.","Since називає момент початку; з he в Present Perfect вживаємо has."),
 mc("I'm waiting for it. Have you finished your homework ___?","yet","just","still","Yet природно ставимо в кінці запитання, коли чекаємо на результат."),
 tr("Вони ніколи не літали літаком.","They have never flown by plane.","They never have fly by plane.","They have ever flown by plane.","Never стоїть після have; fly має третю форму flown."),
],
"family": [
 mc("My aunt's son is my ___.","cousin","nephew","uncle","Дитина тітки або дядька — cousin, двоюрідний брат чи сестра."),
 tr("Ми часто навідуємо бабусю у вихідні.","We often visit our grandmother at weekends.","We often visits our grandmother at weekends.","We are often visit our grandmother at weekends.","З we в Present Simple вживаємо visit без -s."),
 fb("My parents have been married ___ 2005.","since","Since ставимо перед роком або конкретним моментом початку."),
 build("Моя старша сестра навчається в університеті.","My older sister studies at university.","Older порівнює вік; з my sister у Present Simple studies має закінчення -s."),
 mc("Both of my brothers ___ very different.","are","is","be","Both означає «обидва», тому підмет множини потребує are."),
 tr("Дядько переїхав до Канади минулого року.","My uncle moved to Canada last year.","My uncle has move to Canada last year.","My uncle move to Canada last year.","Last year вимагає Past Simple; правильне дієслово move має форму moved."),
 fb("Anna is my cousin. Her mother is my ___.","aunt","Мама двоюрідної сестри для мене — тітка, aunt."),
 build("Діти моєї сестри дуже веселі.","My sister's children are very cheerful.","'s показує належність; children — неправильна множина від child."),
 mc("My grandfather is ___ person in our family.","the oldest","older","old","Найвищий ступінь old — the oldest; перед ним зазвичай ставимо the."),
 tr("У нього дві молодші сестри.","He has two younger sisters.","He have two young sister.","He is two younger sisters.","З he вживаємо has; після two іменник sisters має множину."),
],
"food": [
 mc("There isn't ___ cheese in the fridge.","much","many","a few","Cheese незлічуваний, тому в запереченні вживаємо much."),
 tr("Ми замовили курку з рисом.","We ordered chicken with rice.","We order chicken with rice yesterday.","We were order chicken and rice.","Ordered — Past Simple від order; chicken і rice тут назви їжі."),
 fb("Could I have a ___ of water, please?","bottle","Для тари вживаємо a bottle of water — пляшка води."),
 build("Якщо додаси лимон, чай буде смачнішим.","If you add lemon, the tea will taste better.","У First Conditional після if вживаємо Present Simple, а в іншій частині — will."),
 mc("This soup tastes ___. Could I have the recipe?","delicious","deliciously","deliciousness","Після tastes як дієслова-зв'язки вживаємо прикметник delicious."),
 tr("Вона ще не пробувала індійську їжу.","She hasn't tried Indian food yet.","She didn't tried Indian food yet.","She hasn't try Indian food yet.","Present Perfect: hasn't + третя форма tried; yet стоїть наприкінці."),
 fb("We need ___ eggs to make this cake.","a few","Eggs можна порахувати; a few означає «кілька» зі злічуваною множиною."),
 build("Я волію готувати вдома, а не їсти в кафе.","I prefer cooking at home to eating out.","Після prefer можна вжити -ing; конструкція prefer A to B порівнює вподобання."),
 mc("How ___ flour do we need?","much","many","few","Flour незлічуваний, тому питаємо how much flour."),
 tr("Офіціант приніс рахунок після десерту.","The waiter brought the bill after dessert.","The waiter bringed the bill after dessert.","The waiter has bring the bill after dessert.","Bring — неправильне дієслово; його форма Past Simple — brought."),
],
"home": [
 mc("The kitchen is ___ than the living room.","brighter","brightest","more bright","Для короткого прикметника bright порівняльна форма — brighter than."),
 tr("Ми вже пофарбували стіни.","We've already painted the walls.","We already paint the walls.","We have already paint the walls.","Present Perfect має форму have + painted; already ставимо після have."),
 fb("There are ___ cupboards in this kitchen.","several","Several означає «кілька» і вживається зі злічуваними іменниками у множині."),
 build("Книжкова шафа стоїть навпроти вікна.","The bookcase is opposite the window.","Opposite означає «навпроти»; у місцевому описі вживаємо is."),
 mc("As advice, you ___ leave your shoes by the door.","should","mustn't","couldn't","Should дає пораду; mustn't означає заборону."),
 tr("Коли я прийшов, вони прибирали вітальню.","They were cleaning the living room when I arrived.","They cleaned the living room when I was arrive.","They are cleaning the living room when I arrived.","Тривала дія в минулому — were cleaning; коротка подія — arrived."),
 fb("This room isn't large ___.","enough","Enough після прикметника означає «достатньо»: large enough."),
 build("У ванній кімнаті немає вікна.","There isn't a window in the bathroom.","Для відсутності однієї речі кажемо There isn't a…"),
 mc("We ___ in this flat for three years.","have lived","lived","are living","For three years з дією, що триває донині, вказує на Present Perfect."),
 tr("Диван занадто великий для цієї кімнати.","The sofa is too large for this room.","The sofa is enough large for this room.","The sofa too large this room.","Too + прикметник означає «занадто»; після large потрібне is."),
],
"routine": [
 mc("At the moment, Maya ___ for her exam.","is studying","studies","study","At the moment вказує на дію зараз: Present Continuous, is + studying."),
 tr("Я зазвичай їжджу на роботу потягом.","I usually travel to work by train.","I am usually travel to work by train.","I usual travel to work by train.","Звичку описує Present Simple; usually ставимо перед основним дієсловом."),
 fb("While I was cooking, the phone ___.","rang","Тривалу дію вводить while + Past Continuous; коротку подію передає Past Simple rang."),
 build("Він ще не закінчив ранкове тренування.","He hasn't finished his morning workout yet.","Present Perfect із yet показує, що дія досі не завершена."),
 mc("Yesterday, I ___ my missing keys in the kitchen.","found","was finding","find","Found — завершена дія в Past Simple; дієслово find неправильне."),
 tr("Ми ніколи не працюємо в неділю.","We never work on Sundays.","We don't never work on Sunday.","We are never work on Sundays.","Never уже дає заперечне значення, тому don't не додаємо."),
 fb("She has been awake ___ 6 a.m.","since","Since вводить конкретний час початку; for вводить тривалість."),
 build("О сьомій вони ще їхали додому.","At seven, they were still driving home.","Past Continuous описує дію, яка тривала в конкретний момент минулого."),
 mc("You ___ check your calendar before the meeting.","should","should to","shoulds","Після модального should вживаємо дієслово без to і без закінчення."),
 tr("Вона готує вечерю щоп'ятниці.","She cooks dinner every Friday.","She cook dinner every Friday.","She is cook dinner every Friday.","З she у звичній дії Present Simple дієслово має закінчення -s."),
],
"school": [
 mc("We have ___ homework tonight than yesterday.","less","fewer","little","Homework незлічуване, тому порівнюємо кількість словом less."),
 tr("Учитель попросив нас повторити нові слова.","The teacher asked us to revise the new words.","The teacher asked that we revised the new words.","The teacher asks us revise the new words yesterday.","Ask someone to do something: asked us to revise; yesterday вимагає минулого часу."),
 fb("You ___ wear a helmet in the science lab.","must","Must виражає сильне правило або обов'язок."),
 build("Якщо я добре підготуюся, я складу іспит.","If I prepare well, I will pass the exam.","First Conditional: Present Simple після if та will + дієслово в результаті."),
 mc("This exercise is ___ than the last one.","easier","more easy","easiest","Easy змінює y на i перед -er: easier."),
 tr("Вона навчається в цій школі вже два роки.","She has studied at this school for two years.","She studied at this school since two years.","She is study at this school for two years.","For two years із періодом донині вимагає Present Perfect."),
 fb("You mustn't ___ during the test.","talk","Після mustn't вживаємо початкову форму talk без to."),
 build("Ми ще не отримали результати тесту.","We haven't received the test results yet.","Present Perfect із yet описує очікуваний результат, якого поки немає."),
 mc("Could you ___ me with this question?","help","to help","helping","Після could вживаємо початкову форму дієслова без to."),
 tr("Мені дозволили користуватися словником.","I was allowed to use a dictionary.","I allowed to use a dictionary.","I was allowed use a dictionary.","Пасивна конструкція дозволу: was allowed to + дієслово."),
],
"travel": [
 mc("The flight ___ at 8:30 yesterday morning.","was delayed","is delayed","has delay","Yesterday morning вимагає минулого часу; was delayed — пасивна форма."),
 tr("Ми забронювали номер із видом на море.","We booked a room with a sea view.","We book a room with sea view yesterday.","We have book a room with a sea view.","Booked — Past Simple від book; with a sea view описує номер."),
 fb("If you miss this bus, you ___ have to wait an hour.","will","У First Conditional наслідок після if-частини часто має will."),
 build("Коли ми прибули, екскурсія вже почалася.","When we arrived, the tour had already started.","Past Perfect had started показує дію, що сталася раніше за arrived."),
 mc("You ___ buy a ticket before boarding the train.","have to","has to","must to","З you вживаємо have to; конструкція означає необхідність."),
 tr("Вони загубили багаж під час пересадки.","They lost their luggage during the transfer.","They have lose their luggage during the transfer.","They losed their luggage during the transfer.","Lose — неправильне дієслово; його Past Simple — lost."),
 fb("The hotel is within walking ___.","distance","Within walking distance означає «у пішій доступності»."),
 build("Якщо потяг затримається, ми зателефонуємо в готель.","If the train is delayed, we'll call the hotel.","Після if у First Conditional вживаємо теперішній час, не will."),
 mc("The guide told us ___ our passports safely.","to keep","keep","keeping","Tell someone to do something: told us to keep."),
 tr("Я б хотів місце біля вікна.","I'd like a window seat.","I like a window seat yesterday.","I'd like window sit.","I'd like — ввічливе скорочення I would like; seat означає місце для сидіння."),
],
"weather": [
 mc("It ___ heavily when we left the house.","was raining","rained","has rained","Дощ тривав у момент іншої минулої події: was raining, коли ми вийшли."),
 tr("За прогнозом, завтра буде сонячно.","The forecast says it will be sunny tomorrow.","The forecast says it is sunny yesterday.","The forecast says it will sunny tomorrow.","Для прогнозу майбутнього вживаємо will be + прикметник."),
 fb("The match was cancelled ___ to the storm.","due","Due to означає «через» і вводить причину."),
 build("Поки ми йшли додому, почався сильний дощ.","While we were walking home, it started to rain heavily.","Тривалу дію після while ставимо в Past Continuous; подію — у Past Simple."),
 mc("The temperature has ___ below zero overnight.","dropped","drop","dropping","Present Perfect має have/has + третю форму; drop → dropped."),
 tr("Попри холод, діти продовжували гратися.","Despite the cold, the children continued playing.","Despite it was cold, the children continued playing.","Although the cold, the children continued playing.","Після despite вживаємо іменник або -ing; although потребує повного речення."),
 fb("There may be ___ showers in the afternoon.","heavy","Heavy — прикметник, що описує showers; перед іменником ставимо прикметник."),
 build("Якщо вітер посилиться, політ можуть скасувати.","If the wind gets stronger, the flight may be cancelled.","Після if у First Conditional стоїть Present Simple; may виражає можливість."),
 mc("The roads are wet because it ___ all night.","has been raining","rained","is rain","Present Perfect Continuous описує тривалу дію з видимим результатом зараз."),
 tr("Метеорологи попередили нас про густий туман.","The forecasters warned us about thick fog.","The forecasters warned us for thick fog.","The forecasters warn us about thick fog yesterday.","Warn someone about something: після warned вживаємо about."),
],
"shopping": [
 mc("This jacket is ___ than the one I tried on.","more expensive","expensiver","most expensive","Для довгого прикметника expensive порівняльна форма утворюється з more."),
 tr("Чи можу я повернути цю сорочку?","Could I return this shirt?","Could I to return this shirt?","Can I returned this shirt?","Після could вживаємо початкову форму дієслова без to."),
 fb("These trousers are too ___ for me.","tight","Too + прикметник означає, що річ має надмірну властивість."),
 build("Я купив це зі знижкою.","I bought this at a discount.","Bought — неправильна форма Past Simple від buy; at a discount означає «зі знижкою»."),
 mc("Do you have this shirt in a larger ___?","size","colour","brand","Larger size — більший розмір; colour називає колір."),
 tr("Чек потрібен, щоб обміняти товар.","You need the receipt to exchange an item.","You need receipt for exchange item.","You need the recipe to exchange an item.","Receipt — чек; recipe — рецепт страви. To exchange означає «обміняти»."),
 fb("The shop was ___, so we bought nothing.","closed","Was + closed описує стан крамниці в минулому."),
 build("Ця ціна включає доставку.","This price includes delivery.","З this price в однині в Present Simple вживаємо includes."),
 mc("The blue one isn't ___ enough for the black-tie event.","formal","large","cheap","Adjective + enough: достатньо формальний; enough стоїть після прикметника."),
 tr("Я шукаю подарунок для своєї сестри.","I'm looking for a present for my sister.","I'm looking a present to my sister.","I look for present my sister.","Look for — шукати; for my sister означає, для кого призначений подарунок."),
],
"free_time": [
 mc("He suggested ___ a board game after dinner.","playing","to play","play","Після suggest зазвичай ставимо дієслово з -ing: suggested playing."),
 tr("Я звик прокидатися рано у вихідні.","I'm used to waking up early at weekends.","I use to wake up early at weekends.","I'm used wake up early at weekends.","Be used to + -ing означає «звикнути до чогось»."),
 fb("We ___ a live concert last Friday.","attended","Last Friday вимагає Past Simple; attended означає «відвідали подію»."),
 build("Вона хотіла б навчитися грати на гітарі.","She would like to learn to play the guitar.","Would like + to-infinitive ввічливо виражає бажання."),
 mc("I enjoy ___ photos when I travel.","taking","to take","take","Після enjoy вживаємо дієслово з -ing: enjoy taking photos."),
 tr("Ми дивилися фільм, коли вимкнулося світло.","We were watching a film when the lights went out.","We watched a film when the lights were going out.","We are watching a film when the lights went out.","Дія тривала — were watching; коротка подія — Past Simple went out."),
 fb("She has taken ___ yoga recently.","up","Take up a hobby означає «почати займатися хобі»."),
 build("Якщо погода буде гарною, ми покатаємося на велосипедах.","If the weather is nice, we'll go cycling.","Після if ставимо Present Simple; у результаті — will + go."),
 mc("They aren't keen ___ watching horror films.","on","at","for","Казке кажемо keen on something або keen on doing something."),
 tr("Попри втому, він завершив марафон.","Although he was tired, he finished the marathon.","Despite he was tired, he finished the marathon.","Although being tired, he finished the marathon.","Although вводить підмет і присудок; despite передує іменнику або -ing."),
],
}


def write_level(level: str, topics: dict) -> None:
    path = ROOT / "content" / f"{level}.json"
    current = json.loads(path.read_text(encoding="utf-8"))
    archive_path=ROOT/"content"/"archive"/f"{level}-legacy.json"
    if archive_path.exists():
        legacy=json.loads(archive_path.read_text(encoding="utf-8"))
    else:
        legacy=[row for row in current if not row.get("active",True)]
    # Preserve the first-generation IDs and their historical review meaning, but
    # keep those repeated examples out of new lessons and quizzes.
    for row in legacy:
        row["active"] = False
        row.pop("visual",None)
    generated = []
    for topic, items in topics.items():
        if len(items) != 10:
            raise ValueError(f"{level}/{topic} must have exactly 10 new exercises")
        for offset, item in enumerate(items, 11):
            row = dict(item)
            kind = row.pop("type")
            ident = f"{level}-{topic}-{offset:03}"
            row.update({"id":ident,"topic":topic,"level":level,"tags":[topic],"active":True})
            row.setdefault("prompt_uk", "")
            if kind in {"mc","multiple_choice"}: row["type"] = "multiple_choice"
            elif kind in {"tr","translate_choice"}: row["type"] = "translate_choice"
            elif kind in {"fb","fill_blank"}: row["type"] = "fill_blank"
            elif kind in {"build","build_sentence"}: row["type"] = "build_sentence"
            else: raise ValueError(f"Unknown item type {kind}")
            if row["type"] == "build_sentence": row["options"] = row["answer"].split()
            if level == "A1": row["visual"] = f"assets/a1/{topic}.png"
            generated.append(row)
    archive_path.parent.mkdir(parents=True,exist_ok=True)
    archive_path.write_text(json.dumps(legacy,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    path.write_text(json.dumps(generated,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

def main() -> None:
    write_level("A1",A1)
    write_level("A2",A2)
    print("Added 10 varied active exercises per topic and level; archived IDs retained.")

if __name__ == "__main__": main()
