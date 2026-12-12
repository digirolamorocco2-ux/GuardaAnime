from pathlib import Path
lines=[
[(13,'Sul ciglio della strada|By the roadside|Al borde de la carretera|Au bord de la route|Am Straßenrand|À beira da estrada'),(34,'Uno zoccolo sfiora la strada|A hoof grazes the road|Una pezuña roza la carretera|Un sabot frôle la route|Ein Huf streift die Straße|Um casco toca a estrada'),(74,'Si alza una nuvola di polvere|A cloud of dust rises|Se levanta una nube de polvo|Un nuage de poussière se lève|Eine Staubwolke steigt auf|Sobe uma nuvem de poeira')],
[(23,'Una recinzione nel deserto|A fence in the desert|Una valla en el desierto|Une clôture dans le désert|Ein Zaun in der Wüste|Uma cerca no deserto'),(33,'Un cespuglio oltre il filo|A bush beyond the wire|Un arbusto al otro lado|Un buisson derrière le fil|Ein Busch hinter dem Draht|Um arbusto do outro lado'),(63,'Una scarica elettrica|An electric shock|Una descarga eléctrica|Une décharge électrique|Ein Stromschlag|Uma descarga elétrica'),(83,'Una scia di luce azzurra|A trail of blue light|Una estela de luz azul|Une traînée de lumière bleue|Eine blaue Lichtspur|Um rastro de luz azul')],
[(13,'Il lago ghiacciato|The frozen lake|El lago helado|Le lac gelé|Der zugefrorene See|O lago congelado'),(23,'Un pinguino si avvicina|A penguin approaches|Se acerca un pingüino|Un manchot approche|Ein Pinguin nähert sich|Um pinguim se aproxima'),(53,'Una bacca rossa sul ghiaccio|A red berry on the ice|Una baya roja sobre el hielo|Une baie rouge sur la glace|Eine rote Beere auf dem Eis|Uma baga vermelha no gelo'),(93,'Tra le cime innevate|Among snowy peaks|Entre picos nevados|Parmi les sommets enneigés|Zwischen verschneiten Gipfeln|Entre picos nevados'),(133,'La luce del faro|The lighthouse beam|La luz del faro|La lumière du phare|Das Licht des Leuchtturms|A luz do farol')]]
def stamp(t):return f'00:{t//60:02}:{t%60:02}.000'
for n,rows in enumerate(lines,1):
 for i,lang in enumerate('it en es fr de pt'.split()):
  Path(__file__).with_name('tracks').joinpath(f'caminandes-{n}-{lang}.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(f'{stamp(t)} --> {stamp(t+4)}\n[{s.split("|")[i]}]' for t,s in rows)+'\n')
classic={
'namakura-gatana':[
(8,'Un samurai sorride|A samurai smiles|Un samurái sonríe|Un samouraï sourit|Ein Samurai lächelt|Um samurai sorri'),
(48,'Davanti alla bottega|Outside the shop|Frente a la tienda|Devant la boutique|Vor dem Laden|Em frente à loja'),
(88,'Il mercante lo osserva|The merchant watches him|El vendedor lo observa|Le marchand le regarde|Der Händler beobachtet ihn|O comerciante observa-o'),
(128,'Le case si stagliano in lontananza|Houses stand out in the distance|Se ven casas a lo lejos|Des maisons se dessinent au loin|In der Ferne stehen Häuser|Vêem-se casas ao longe'),
(208,'Ombre tra gli alberi|Shadows among the trees|Sombras entre los árboles|Ombres entre les arbres|Schatten zwischen Bäumen|Sombras entre as árvores'),
(248,'Una figura avanza nel buio|A figure walks in the dark|Una figura avanza en la oscuridad|Une silhouette avance dans la nuit|Eine Gestalt geht durch die Dunkelheit|Uma figura avança no escuro')],
'kobutori-jiisan':[
(28,'Un anziano siede sulla veranda|An old man sits on the veranda|Un anciano se sienta en el porche|Un vieil homme est assis sous la véranda|Ein alter Mann sitzt auf der Veranda|Um velho está sentado na varanda'),
(68,'Si china vicino a un ceppo|He bends beside a stump|Se inclina junto a un tocón|Il se penche près d’une souche|Er beugt sich neben einem Baumstumpf|Ele inclina-se junto a um tronco'),
(148,'Pipistrelli nella notte|Bats in the night|Murciélagos en la noche|Des chauves-souris dans la nuit|Fledermäuse in der Nacht|Morcegos na noite'),
(168,'Un uomo sbircia da dietro un albero|A man peeks from behind a tree|Un hombre se asoma tras un árbol|Un homme regarde derrière un arbre|Ein Mann lugt hinter einem Baum hervor|Um homem espreita atrás de uma árvore'),
(268,'La danza nel bosco|A dance in the woods|Un baile en el bosque|Une danse dans les bois|Ein Tanz im Wald|Uma dança na floresta'),
(368,'Due figure si fronteggiano|Two figures face each other|Dos figuras se miran|Deux silhouettes face à face|Zwei Gestalten stehen sich gegenüber|Duas figuras frente a frente'),
(468,'Due vicini sulla veranda|Two neighbours on the veranda|Dos vecinos en el porche|Deux voisins sous la véranda|Zwei Nachbarn auf der Veranda|Dois vizinhos na varanda'),
(488,'Una sagoma davanti alla luna|A silhouette against the moon|Una silueta ante la luna|Une silhouette devant la lune|Ein Schatten vor dem Mond|Uma silhueta diante da lua'),
(548,'Il musicista e il tamburo|The musician and the drum|El músico y el tambor|Le musicien et le tambour|Der Musiker und die Trommel|O músico e o tambor')]}
for slug,rows in classic.items():
 for i,lang in enumerate('it en es fr de pt'.split()):
  Path(__file__).with_name('tracks').joinpath(f'{slug}-{lang}.vtt').write_text('WEBVTT\n\n'+'\n\n'.join(f'{stamp(t)} --> {stamp(t+4)}\n[{s.split("|")[i]}]' for t,s in rows)+'\n')
