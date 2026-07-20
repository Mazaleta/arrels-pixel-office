import Phaser from 'phaser'

const WIDTH = 720
const HEIGHT = 480
const TILE = 24

export class OfficeScene extends Phaser.Scene {
  constructor(private readonly workerNames: readonly string[]) {
    super('office')
  }

  create() {
    this.cameras.main.setBackgroundColor('#17142b')
    const graphics = this.add.graphics()

    graphics.fillStyle(0x211d3c)
    graphics.fillRect(0, 0, WIDTH, HEIGHT)

    for (let y = 0; y < HEIGHT; y += TILE) {
      for (let x = 0; x < WIDTH; x += TILE) {
        graphics.fillStyle((x / TILE + y / TILE) % 2 === 0 ? 0x272244 : 0x2b264b)
        graphics.fillRect(x, y, TILE, TILE)
      }
    }

    graphics.fillStyle(0x312a55)
    graphics.fillRect(24, 24, WIDTH - 48, 58)
    graphics.fillStyle(0x9c8cff)
    graphics.fillRect(48, 42, 124, 20)
    graphics.fillStyle(0x6be0ac)
    graphics.fillRect(188, 42, 52, 20)
    graphics.fillStyle(0xf3b66f)
    graphics.fillRect(256, 42, 82, 20)

    this.drawDesk(graphics, 128, 176)
    this.drawDesk(graphics, 420, 176)
    this.drawPlant(graphics, 60, 354)
    this.drawPlant(graphics, 630, 354)
    this.drawCoffeeMachine(graphics, 316, 314)

    const firstName = this.workerNames[0] ?? 'worker-1'
    const secondName = this.workerNames[1] ?? 'worker-2'
    const luma = this.createWorker(214, 286, 0xe99ac8, firstName.toUpperCase())
    const niko = this.createWorker(506, 286, 0x77c8e8, secondName.toUpperCase())
    this.tweens.add({ targets: luma, y: luma.y - 3, duration: 850, yoyo: true, repeat: -1 })
    this.tweens.add({ targets: niko, y: niko.y - 3, duration: 980, yoyo: true, repeat: -1, delay: 160 })

    const workers: Record<string, Phaser.GameObjects.Container> = { [firstName]: luma, [secondName]: niko }
    const destinations = {
      luma: { waiting: { x: 214, y: 286 }, working: { x: 214, y: 248 }, coffee: { x: 336, y: 306 } },
      niko: { waiting: { x: 506, y: 286 }, working: { x: 506, y: 248 }, coffee: { x: 386, y: 306 } },
    }
    const onWorkerState = (event: Event) => {
      const { worker, state } = (event as CustomEvent<{ worker: string; state: string }>).detail
      const target = workers[worker]
      if (!target) return
      const key = state === 'coffee' ? 'coffee' : state === 'working' || state === 'review' ? 'working' : 'waiting'
      const slot = worker === firstName ? 'luma' : 'niko'
      this.tweens.add({ targets: target, ...destinations[slot][key], duration: 650, ease: 'Power2' })
    }
    window.addEventListener('arrels:worker-state', onWorkerState)
    this.events.once(Phaser.Scenes.Events.SHUTDOWN, () => {
      window.removeEventListener('arrels:worker-state', onWorkerState)
    })

    this.add.text(WIDTH / 2, 112, 'ARRELS STUDIO', {
      color: '#c9bdff',
      fontFamily: 'monospace',
      fontSize: '20px',
      fontStyle: 'bold',
    }).setOrigin(0.5)

    this.add.text(WIDTH / 2, 435, 'Escena base · OFFICE-02', {
      color: '#8f87a6',
      fontFamily: 'monospace',
      fontSize: '14px',
    }).setOrigin(0.5)
  }

  private drawDesk(graphics: Phaser.GameObjects.Graphics, x: number, y: number) {
    graphics.fillStyle(0x614b54)
    graphics.fillRect(x, y, 172, 86)
    graphics.fillStyle(0xa47862)
    graphics.fillRect(x - 8, y, 188, 18)
    graphics.fillStyle(0x151329)
    graphics.fillRect(x + 54, y - 48, 68, 48)
    graphics.fillStyle(0x8bd6d1)
    graphics.fillRect(x + 60, y - 42, 56, 34)
    graphics.fillStyle(0x40375e)
    graphics.fillRect(x + 80, y, 18, 20)
    graphics.fillStyle(0x3d3244)
    graphics.fillRect(x + 12, y + 18, 14, 68)
    graphics.fillRect(x + 146, y + 18, 14, 68)
  }

  private drawPlant(graphics: Phaser.GameObjects.Graphics, x: number, y: number) {
    graphics.fillStyle(0xb87257)
    graphics.fillRect(x, y, 48, 48)
    graphics.fillStyle(0x62bf83)
    graphics.fillRect(x + 18, y - 52, 12, 56)
    graphics.fillRect(x - 2, y - 38, 32, 14)
    graphics.fillRect(x + 20, y - 26, 34, 14)
  }

  private drawCoffeeMachine(graphics: Phaser.GameObjects.Graphics, x: number, y: number) {
    graphics.fillStyle(0x413956)
    graphics.fillRect(x, y, 86, 74)
    graphics.fillStyle(0xd8d0ff)
    graphics.fillRect(x + 12, y + 10, 62, 18)
    graphics.fillStyle(0x17142b)
    graphics.fillRect(x + 22, y + 36, 42, 26)
    graphics.fillStyle(0xf3b66f)
    graphics.fillRect(x + 34, y + 48, 20, 18)
    graphics.fillStyle(0x6be0ac)
    graphics.fillRect(x + 66, y + 14, 5, 5)
  }

  private createWorker(x: number, y: number, shirtColor: number, name: string) {
    const parts = [
      this.add.rectangle(0, -34, 28, 28, 0xe6b38c),
      this.add.rectangle(0, -8, 34, 28, shirtColor),
      this.add.rectangle(-10, 18, 12, 26, 0x292442),
      this.add.rectangle(10, 18, 12, 26, 0x292442),
      this.add.rectangle(-7, -38, 4, 4, 0x17142b),
      this.add.rectangle(7, -38, 4, 4, 0x17142b),
    ]
    const worker = this.add.container(x, y, parts)
    this.add.text(x, y + 40, name, {
      color: '#d8d0ff',
      fontFamily: 'monospace',
      fontSize: '12px',
      fontStyle: 'bold',
    }).setOrigin(0.5)
    return worker
  }
}

export const officeGameSize = { width: WIDTH, height: HEIGHT }
