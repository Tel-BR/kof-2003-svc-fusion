# KOF 2003 SVC Fusion

_[Português abaixo](#português-brasil)_

An experimental native PC project bringing fighters from **SNK vs. Capcom: SVC Chaos** into **The King of Fighters 2003**, with the long-term goal of making both rosters available in local Versus play.

The first milestone uses KOF 2003 as the base game and imports SVC-exclusive fighters under KOF 2003 rules, in the original MVS team format. The first group is the Special Operations trio: Guile, Dhalsim and Chun-Li.

## Current status

- A modifiable Windows build of an existing KOF 2003 port was prepared locally. A 6,000-frame MVS control reported zero state divergences and zero interpreter fallback.
- Guile, Dhalsim and Chun-Li are installed in the local test build (the Rehearsal), each in its own slot, with selection screen entries, intros and idle stances. Basic combat is still in progress: aerial attacks, throws, received grabs, guarding and the last-fighter KO are open tickets.
- There is no release ready for players. The first public release will be a local preparer, not a game download: you point it at your own cartridge and BIOS dumps and the result stays on your machine. It waits for basic combat to close. See the [first-release assessment](docs/release/first-release-assessment.md).

Read the [first import specification](docs/specs/first-svc-character-import/spec.md), [implementation tickets](docs/specs/first-svc-character-import/issues/), and [long-term Versus map](docs/wayfinder/versus-fusion/map.md). The [Windows build guide](docs/specs/first-svc-character-import/native-mvs-windows.md) documents the local reference build.

## Projects used

The current native KOF 2003 baseline uses **The King of Fighters 2003 static recompilation by omegakatana92**. We tested its Windows v0.1.0 release and built a modifiable player locally from its published source, using our own cartridge and BIOS inputs. The port's original project code is licensed under PolyForm Noncommercial 1.0.0. [KOF 2003 project](https://github.com/omegakatana92/The-King-of-Fighters-2003) · [v0.1.0 release](https://github.com/omegakatana92/The-King-of-Fighters-2003/releases/tag/v0.1.0)

The port is built on **neogeorecomp by sp00nznet**. For the local build we use an adapted copy of the toolkit published in omegakatana92's Samurai Shodown project and the build configuration in this repository. [neogeorecomp](https://github.com/sp00nznet/neogeorecomp) · [Adapted toolkit](https://github.com/omegakatana92/Samurai-Shodown-Recomp/tree/c745e97211a81eefdfb436a1cabd8570d3eae90d/neogeorecomp) · [Build guide](docs/specs/first-svc-character-import/native-mvs-windows.md)

## Contributing

Contributions to research, testing, native recompilation, Neo Geo hardware knowledge, graphics and animation formats, and game mechanics are welcome. The project uses local Markdown tickets while the first playable milestone is being developed. Describe your findings without posting game data.

## Game files and third-party code

Supply your own cartridge and BIOS dumps. ROMs, BIOS files, generated game code, extracted assets, captures and traces containing game data stay in the git-ignored `private/` directory. Do not upload them to the repository, issues, or pull requests.

The existing KOF 2003 port and its adapted toolkit are separate third-party projects. Their source and licenses remain with those projects and are kept outside this repository's tracked files.

## License and affiliation

The owner chose PolyForm Noncommercial 1.0.0 for this project's own code. The `LICENSE` file and the third-party notices will be added before the first release. Third-party code stays outside this repository.

Using or distributing the KOF 2003 port and modifications of it remains subject to that port's PolyForm Noncommercial terms, including its noncommercial-use and notice requirements. The license for this repository's own contributions is PolyForm Noncommercial 1.0.0 (file pending). Check the licenses and notices for each separately obtained dependency. [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0) · [Port license status](https://github.com/omegakatana92/The-King-of-Fighters-2003/blob/v0.1.0/LICENSE-STATUS.md)

This independent fan project is not affiliated with or endorsed by SNK or Capcom. All trademarks belong to their respective owners.

---

# Português (Brasil)

Um projeto experimental de port nativo para PC que traz lutadores de **SNK vs. Capcom: SVC Chaos** para **The King of Fighters 2003**. O objetivo de longo prazo é disponibilizar os dois elencos em partidas Versus locais.

O primeiro marco usa o KOF 2003 como jogo base e importa lutadores exclusivos do SVC sob as regras do KOF 2003, no formato original de equipes do MVS. O primeiro grupo é o trio Special Operations: Guile, Dhalsim e Chun-Li.

## Situação atual

- Um build Windows modificável de um port existente de KOF 2003 foi preparado localmente. Um controle MVS de 6.000 quadros registrou zero divergências de estado e zero retornos ao interpretador.
- Guile, Dhalsim e Chun-Li estão instalados no build local de teste (o Ensaio), cada um no seu slot, com entradas na seleção, intros e poses paradas. O combate básico ainda está em andamento: ataques aéreos, arremessos, agarrões recebidos, defesa e o KO do último lutador são tickets abertos.
- Ainda não há uma versão disponível para jogadores. O primeiro release público será um preparador local, não um download do jogo: você aponta os seus próprios dumps de cartucho e BIOS e o resultado fica na sua máquina. Ele espera o combate básico fechar. Veja a [avaliação do primeiro release](docs/release/first-release-assessment.md).

Consulte a [especificação da primeira importação](docs/specs/first-svc-character-import/spec.md), os [tickets de implementação](docs/specs/first-svc-character-import/issues/) e o [mapa do Versus](docs/wayfinder/versus-fusion/map.md). O [guia de build Windows](docs/specs/first-svc-character-import/native-mvs-windows.md) documenta a preparação local.

## Projetos utilizados

A base nativa atual de KOF 2003 usa o projeto **The King of Fighters 2003 static recompilation, de omegakatana92**. Testamos a versão Windows v0.1.0 e compilamos localmente um executável modificável a partir do código publicado, usando nossos próprios arquivos de cartucho e BIOS. O código original do projeto do port usa a licença PolyForm Noncommercial 1.0.0. [Projeto KOF 2003](https://github.com/omegakatana92/The-King-of-Fighters-2003) · [Versão v0.1.0](https://github.com/omegakatana92/The-King-of-Fighters-2003/releases/tag/v0.1.0)

O port é baseado no **neogeorecomp, de sp00nznet**. Para o build local, usamos uma cópia adaptada do toolkit publicada no projeto Samurai Shodown de omegakatana92 e a configuração de build deste repositório. [neogeorecomp](https://github.com/sp00nznet/neogeorecomp) · [Toolkit adaptado](https://github.com/omegakatana92/Samurai-Shodown-Recomp/tree/c745e97211a81eefdfb436a1cabd8570d3eae90d/neogeorecomp) · [Guia de build](docs/specs/first-svc-character-import/native-mvs-windows.md)

## Como contribuir

São bem-vindas contribuições em pesquisa, testes, recompilação nativa, hardware Neo Geo, formatos de gráficos e animação e mecânicas de luta. O projeto usa tickets locais em Markdown durante o desenvolvimento do primeiro marco jogável. Descreva suas descobertas sem publicar dados dos jogos.

## Arquivos dos jogos e código de terceiros

Cada participante fornece seus próprios dumps dos cartuchos e da BIOS. ROMs, BIOS, código gerado dos jogos, recursos extraídos, capturas e traces com dados dos jogos ficam na pasta `private/`, ignorada pelo Git. Não envie esses arquivos para o repositório, issues ou pull requests.

O port existente de KOF 2003 e seu toolkit adaptado são projetos de terceiros separados. Seus códigos e licenças permanecem nesses projetos e ficam fora dos arquivos versionados aqui.

## Licença e vínculo

O dono escolheu a PolyForm Noncommercial 1.0.0 para o código próprio deste projeto. O arquivo `LICENSE` e os avisos de terceiros serão adicionados antes do primeiro release. Código de terceiros fica fora deste repositório.

O uso e a distribuição do port de KOF 2003 e de modificações dele continuam sujeitos aos termos PolyForm Noncommercial do próprio port, incluindo as condições de uso não comercial e de avisos. A licença das contribuições próprias deste repositório é a PolyForm Noncommercial 1.0.0 (arquivo pendente). Confira as licenças e os avisos de cada dependência obtida separadamente. [PolyForm Noncommercial 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0) · [Licença do port](https://github.com/omegakatana92/The-King-of-Fighters-2003/blob/v0.1.0/LICENSE-STATUS.md)

Este é um projeto independente de fãs, sem vínculo ou endosso da SNK ou da Capcom. As marcas pertencem aos respectivos proprietários.
