import { useEffect, useRef } from 'react'
import Phaser from 'phaser'
import { OfficeScene, officeGameSize } from './OfficeScene'

type Props = { workers: string[] }

export function PhaserOffice({ workers }: Props) {
  const hostRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!hostRef.current) return

    const game = new Phaser.Game({
      type: Phaser.AUTO,
      parent: hostRef.current,
      width: officeGameSize.width,
      height: officeGameSize.height,
      backgroundColor: '#17142b',
      pixelArt: true,
      antialias: false,
      scene: new OfficeScene(workers.slice(0, 2)),
      scale: {
        mode: Phaser.Scale.FIT,
        autoCenter: Phaser.Scale.CENTER_BOTH,
      },
    })

    return () => game.destroy(true)
  }, [workers])

  return <div className="phaser-office" ref={hostRef} aria-label="Escena pixel art de la oficina Arrels" />
}
