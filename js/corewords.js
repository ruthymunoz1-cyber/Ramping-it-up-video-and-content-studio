/* Core Words starter lists (Spanish, Latin American, tú). Loads into the Vocabulary Card Grid.
   Format per line: word | English | picture idea | sentence | sentence English
   Our own selection of high-use, picturable words — edit freely. */
(function () {
  const LISTS = {
    "Action verbs (18)": [
      "correr | to run | a woman running in a park | Ella corre. | She runs.",
      "comer | to eat | a man eating a sandwich at a table | Él come. | He eats.",
      "beber | to drink | a girl drinking a glass of water | Ella bebe agua. | She drinks water.",
      "caminar | to walk | two friends walking on a path | Nosotros caminamos. | We walk.",
      "hablar | to speak | a man talking on a stage with a microphone | Él habla. | He speaks.",
      "escribir | to write | a woman writing in a notebook | Ella escribe. | She writes.",
      "leer | to read | an older man reading a book in an armchair | Él lee. | He reads.",
      "dormir | to sleep | a person sleeping in a bed | Yo duermo. | I sleep.",
      "cantar | to sing | a woman singing into a microphone | Tú cantas. | You sing.",
      "bailar | to dance | a couple dancing | Ellos bailan. | They dance.",
      "abrir | to open | a hand opening a door | Yo abro la puerta. | I open the door.",
      "cerrar | to close | a hand closing a window | Yo cierro la ventana. | I close the window.",
      "comprar | to buy | a woman paying at a market stall | Ella compra pan. | She buys bread.",
      "trabajar | to work | a man working at a computer | Usted trabaja. | You work.",
      "jugar | to play | children playing with a ball | Ellos juegan. | They play.",
      "ayudar | to help | a young man helping an older woman cross the street | Yo ayudo. | I help.",
      "llamar | to call | a person holding a phone to their ear | Ella llama. | She calls.",
      "mirar | to look | a boy looking through a window | Él mira. | He looks."
    ],
    "Cognates (18)": [
      "la familia | the family | a family of four posing together | Mi familia es grande. | My family is big.",
      "el hospital | the hospital | a hospital building with a red cross sign | El hospital es grande. | The hospital is big.",
      "el restaurante | the restaurant | a small restaurant with tables and a waiter | El restaurante es bonito. | The restaurant is pretty.",
      "el teléfono | the telephone | a smartphone on a table | El teléfono es nuevo. | The phone is new.",
      "la música | the music | a person with headphones and musical notes | Me gusta la música. | I like music.",
      "el doctor | the doctor | a doctor with a stethoscope | El doctor es amable. | The doctor is kind.",
      "el animal | the animal | a dog, a cat and a horse together | Es un animal. | It is an animal.",
      "el chocolate | the chocolate | a bar of chocolate with a bite taken | Me gusta el chocolate. | I like chocolate.",
      "el banco | the bank | a bank building with columns | El banco está cerca. | The bank is nearby.",
      "el mapa | the map | a hand holding an open map | El mapa es útil. | The map is useful.",
      "el hotel | the hotel | a hotel building with a sign | El hotel es cómodo. | The hotel is comfortable.",
      "la televisión | the television | a family watching TV | La televisión es grande. | The television is big.",
      "el café | the coffee | a steaming cup of coffee | El café está caliente. | The coffee is hot.",
      "el piano | the piano | a person playing a piano | El piano es antiguo. | The piano is old.",
      "el tomate | the tomato | a ripe red tomato | El tomate es rojo. | The tomato is red.",
      "el elefante | the elephant | an elephant standing in grass | El elefante es enorme. | The elephant is enormous.",
      "la fruta | the fruit | a bowl of mixed fruit | La fruta es fresca. | The fruit is fresh.",
      "el color | the color | paint swatches in many colors | Mi color favorito es el azul. | My favorite color is blue."
    ],
    "Everyday phrases (18)": [
      "¿Cómo estás? | How are you? | two friends greeting each other | Estoy bien, gracias. | I'm fine, thank you.",
      "Mucho gusto | Nice to meet you | two people shaking hands | Mucho gusto en conocerte. | Nice to meet you.",
      "Por favor | Please | a woman politely asking for something at a counter | Un café, por favor. | A coffee, please.",
      "Gracias | Thank you | a man receiving a gift and smiling | Muchas gracias. | Thank you very much.",
      "De nada | You're welcome | a woman smiling and handing over a bag | De nada. | You're welcome.",
      "Lo siento | I'm sorry | a man with a sorry face holding a spilled cup | Lo siento mucho. | I'm very sorry.",
      "No entiendo | I don't understand | a woman looking confused at a sign | No entiendo. | I don't understand.",
      "¿Puedes repetir? | Can you repeat? | a man cupping his ear toward a speaker | ¿Puedes repetir, por favor? | Can you repeat, please?",
      "¿Cuánto cuesta? | How much does it cost? | a customer holding a shirt and asking the seller | ¿Cuánto cuesta esto? | How much does this cost?",
      "¿Dónde está el baño? | Where is the bathroom? | a traveler asking a hotel clerk | ¿Dónde está el baño? | Where is the bathroom?",
      "Tengo hambre | I'm hungry | a boy holding his stomach beside an empty plate | Tengo mucha hambre. | I'm very hungry.",
      "Tengo sed | I'm thirsty | a runner wiping their forehead beside a water bottle | Tengo sed. | I'm thirsty.",
      "Necesito ayuda | I need help | a woman with heavy bags waving for help | Necesito ayuda, por favor. | I need help, please.",
      "¿Qué hora es? | What time is it? | a person pointing at a wall clock | ¿Qué hora es? | What time is it?",
      "Buenos días | Good morning | a person stretching by a sunny window | Buenos días. | Good morning.",
      "Buenas noches | Good night | a person turning off a bedside lamp | Buenas noches. | Good night.",
      "Me gusta | I like it | a man giving a thumbs up at a painting | Me gusta mucho. | I like it a lot.",
      "Quiero agua | I want water | a girl reaching for a glass of water | Quiero agua, por favor. | I want water, please."
    ]
  };
  const orig = Views.visuals, origBind = Bind.visuals;
  Views.visuals = () => orig().replace('<label class="f-label">One card per line:',
    `<label class="f-label">Core Words starter lists (edit freely)</label><select id="vc-starter"><option value="">— load a starter list —</option>${Object.keys(LISTS).map(k => `<option>${k}</option>`).join("")}</select>
     <label class="f-label">One card per line:`);
  Bind.visuals = (...a) => {
    origBind && origBind(...a);
    const s = document.getElementById("vc-starter");
    if (s) s.onchange = () => { if (!s.value) return; const t = document.getElementById("vc-words"); t.value = LISTS[s.value].join("\n"); document.getElementById("vc-title").value = s.value.replace(/ \(\d+\)/, ""); t.dispatchEvent(new Event("input", { bubbles: true })); };
  };
})();
