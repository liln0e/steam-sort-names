# Putting the names into Steam

The skill gives you a list of `sort name -> real name` lines. You can paste
each one by hand (right-click the game → **Properties** → **Sort as**), which
is fine for a handful of games. For a whole library, one at a time is slow
and easy to get wrong, so this guide covers the method I used for about 190
games at once:

1. [Start from a clean library](#1-start-from-zero): remove every sort name
   you had before, so old names don't split your sagas.
2. [Write all your names in one go](#2-write-your-names) straight into
   Steam's own file, and let Steam upload them to the cloud.
3. [Order the wishlist the same way](#3-order-the-wishlist), which has no
   sort names.

All of it is done with the `steam-sort steam` and `steam-sort wishlist`
commands ([install the CLI](install.md#step-1--install-the-cli-windows-macos-linux)).
They work the same on Windows, macOS and Linux.

> [!WARNING]
> This edits a Steam file that Valve does not document. Everything here was
> worked out by reading the file and how Steam treats it (November 2026), and
> Steam could change it at any time. **The CLI always makes a backup before
> writing**, never writes while Steam is running, and only writes when you add
> `--write`. Without it, every command is a dry run.

## How Steam stores sort names

Each Steam account has a folder with a file that holds every sort name:

| System | File |
|---|---|
| Windows | `C:\Program Files (x86)\Steam\userdata\<account>\config\cloudstorage\cloud-storage-namespace-3.json` |
| macOS | `~/Library/Application Support/Steam/userdata/<account>/config/cloudstorage/…` |
| Linux | `~/.steam/steam/userdata/<account>/config/cloudstorage/…` (or `~/.local/share/Steam/…`, or the Flatpak folder) |

On Windows the Steam folder is read from the registry first, so Steam installed
on another drive is found too.

Each game is an entry with its app id:

```json
["345350", {"key": "345350", "timestamp": 1795236220, "value": "{\"sa\":\"Final Fantasy 13-3\"}", "version": "695"}]
```

The details that matter:

* **A removed name stays in the file.** The entry loses its `value` and gets
  `"is_deleted": true`.
* **Changes are queued for the cloud** in
  `cloud-storage-namespace-3.modified.json`, a list of app ids. When Steam
  starts, it uploads those entries, gives them a new `version`, raises the
  version in `cloud-storage-namespaces.json` and empties the list.
* **Steam must be fully closed while you edit**, or it overwrites the file
  when it closes. Your other computers then get the names from the cloud.

So a change is: rewrite the changed entries (without `version`), queue their
app ids and start Steam. That's what `steam-sort steam apply` does.

## What you need

* **Your names**: the `sort name -> real name` lines from the skill, or your
  registry. Put them in a text or Markdown file.
* **The app id of each game.** The CLI finds it in four ways:
  * from a **library list with store links**, one game per line:
    `Half-Life 2: https://store.steampowered.com/app/220`. Your AI can make
    it from your library if it has the links, or you can copy them from the
    store pages;
  * from the name itself, written as `Half Life 02 -> Half-Life 2 (app 220)`;
  * from Steam: a game that already has exactly that sort name is found
    automatically;
  * from Steam's own cache (`appcache/packageinfo.vdf` and `appinfo.vdf`, which
    newer clients split into `appcache/appinfo/appinfo_00.vdf` … `appinfo_ff.vdf`), for
    a game you got after making the library list. Only games that one of your
    licences grants are used, and the dry run lists them under *found … only
    in Steam's own cache*, so you can check them.

  Games it can't find (for example, wishlist games you don't own yet) are
  listed as *skipped* and left alone.

To see what Steam knows about one game, including whether its store page
carries the *Adult Only Sexual Content* notice (handy for an adult category),
ask for it by name or app id:

```text
$ steam-sort steam info "Half-Life 2"
Half-Life 2 (app 220)
  type      game
  released  2004-11-16
  licence   yes (a known package grants it)
  mature    Frequent Violence or Gore, General Mature Content
  sort name Half Life 02
```

## 1. Start from zero

Quit Steam completely: **Steam → Exit**. Closing the window isn't enough. Then
check what the CLI sees:

```text
$ steam-sort steam where
folder   C:\Program Files (x86)\Steam\userdata\<account>\config\cloudstorage
account  <account>  (SteamID64 <id>)
names    144 active, 12 removed
upload   nothing pending (version 694)
steam    closed
```

Save your current names as a readable list, so you can go back to them:

```text
steam-sort steam export -o sort-names-before.txt
```

There are two ways to start clean:

* `steam-sort steam apply names.md --library library.md --clean` sets your
  names **and** removes every other sort name in one step. This is the one I
  used.
* `steam-sort steam clear` only removes every sort name, without setting new
  ones.

> [!IMPORTANT]
> Only use `--clean` with your **complete** list. Any game missing from the
> file loses its sort name. The dry run shows each one as `clear`, so read it
> first.

## 2. Write your names

First the dry run. It shows every change and writes nothing:

```text
$ steam-sort steam apply names.md --library library.md --clean
  set    Half-Life 2 (app 220): (none)  =>  Half Life 02
  set    Resident Evil 6 (app 221040): Resident Evil 05  =>  Resident Evil 06
  clear  app 1382330: Persona 5 Strikers
...
150 to set, 2 to clear, 40 already right
Dry run: nothing was written. Add --write (with Steam closed) to apply.
```

If it looks right, write it:

```text
steam-sort steam apply names.md --library library.md --clean --write
```

This:

1. checks that Steam is closed, and stops if it isn't;
2. copies the whole `cloudstorage` folder to `~/steam-sort-backups/`, with a
   `previous-names.txt` listing every name it replaced;
3. writes the new names in Steam's own format, touching nothing else, and
   queues the changed app ids for upload.

Now **start Steam** and wait about a minute while it uploads. Then check it:

```text
$ steam-sort steam verify names.md --library library.md --clean
OK: 190 sort names in Steam, all uploaded (version 695)
```

If it says changes are *waiting to upload*, Steam hasn't synced yet: wait a
bit and run it again. Finally, have a look at the library itself.

**Adding games later** works the same, without `--clean`: put the new lines in
a file (or use your whole registry) and run `apply` again. Only the games
whose name changes are touched.

**Undoing it**: apply the list you exported at the start, with `--clean`:

```text
steam-sort steam apply sort-names-before.txt --clean --write
```

You can also copy a backup folder back by hand, but then Steam may replace it
with the cloud copy. Applying the old list goes through the cloud like any
other change.

## 3. Order the wishlist

The wishlist has no sort names, but on the wishlist page every game has a
**position box** where you can type its place. `steam-sort` works out the
positions: it sorts the wishlist with the same rules, using your registry's
sort names for the games that have one and the official title (skipping
*The* / *A*) for the rest.

```text
$ steam-sort wishlist order wishlist.md --registry registry.md
   1  1666: Amsterdam
   2  Assassin's Creed Black Flag Resynced   [Assassin's Creed 04-2]
   3  Assassin's Creed Syndicate   [Assassin's Creed 06]
...
```

`wishlist.md` is the wishlist with store links, like the library list.

Then, in Steam (the app or the website), open **your wishlist** and go down
this list from the top. For each game, search it on the page and type its
number in its position box. Because every game you place pushes down the ones
not placed yet, going from 1 to the end leaves the exact order.

Things that went wrong in practice:

* **Typing the number is not enough.** Press Enter and then click somewhere
  empty on the page; the position is only saved when the box loses focus.
* **The search box matches any part of a name.** Searching *Vengeance* also
  finds *Metal Gear Rising: Revengeance*, and you may move the wrong game.
  Search for words only that game has, and check the title before typing.
* **Games with position 0 are not ranked yet** (often ones you just added).
  Steam shows them after every ranked game, and typing the last position on
  one of them does nothing. Put it at any position, then move the game that
  should be there onto that same position.
* **Only touch the position boxes** (and *Remove* for games you want gone).
  The page also has *Add to Cart*; an AI doing this for you should never
  press it.

To check it, run:

```text
$ steam-sort wishlist check wishlist.md --registry registry.md
OK: the 66 games are in the right order
```

It reads your wishlist from Steam's public `IWishlistService/GetWishlist` API,
so the wishlist must be public (*Profile → Edit profile → Privacy settings*).
It takes your SteamID from your Steam folder, or you can pass `--steamid`.
If something is off, it tells you which games to move and where.

When you remove games, Steam leaves gaps in the numbering. The order is
still right, but `check` mentions it. Moving any game and putting it back
renumbers them. Games still at position 0 are listed apart, as shown last.

## If something goes wrong

* **`several Steam accounts found`**: add `--account <id>` (the number from
  `steam-sort steam where` or the `userdata` folder name).
* **`no Steam sort names found`**: Steam is somewhere the tool didn't look. Add
  `--steam-dir "D:\Steam"` (the folder that contains `userdata`).
* **`could not tell whether Steam is running`**: make sure it is closed and
  add `--force`.
* **A name `matches several apps`**: the library has two games with that name
  (a demo, a soundtrack…). Write the line as `Sort name -> Title (app N)`.
* **The names vanished after starting Steam**: Steam was still running in
  the background when you wrote them. Copy back the backup from
  `~/steam-sort-backups/`, or apply your list again with Steam really closed.

## What has been tested

* The commands are covered by automated tests on Windows, macOS and Linux,
  using a fake Steam folder: dry run, writing, backups, the upload queue,
  `verify`, `clear`, `export` and the wishlist check. The files are replaced
  in one step, so a crash or a full disk never leaves them half written.
* On my real library (Windows) I ran `where`, `export`, the dry run of
  `apply`, `verify` and `wishlist check`. They read my real files and matched
  what Steam has.
* The writing itself is the method that put my ~190 names into Steam in
  November 2026, there with two PowerShell scripts. In December 2026 I redid
  my whole library with this command: `steam clear --write`, start Steam,
  then `steam apply … --clean --write` and `steam verify`. All 192 names came
  back, synced to the cloud, identical to the ones I had before.
* Soundtracks and tools accept a custom sort name like any game (*Properties →
  Customization*). This was seen in the code of the Steam client, not
  tried yet. They only show in the library when its type filter includes them.
* The folders for macOS and Linux are Steam's usual ones, not tried on a real
  machine. If yours is elsewhere, use `--steam-dir`.
