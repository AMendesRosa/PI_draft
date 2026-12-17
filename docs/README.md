# Documentación de referencia

Hojas de datos y documentos citados en el informe, ordenados por fabricante y por tema. Cada documento lleva la clave con la que se cita en `bibliografia.bib`.

## Estructura

```
docs/
  referencia/                SAT e informes de las PS
  hojas_de_datos/            Componentes y materiales, una carpeta por fabricante
  referencias/
    normas/                  CDS, PC/104, IARU, UIT
    transpondedores/         Misiones, mezcladores y presupuesto de energía
    amplificadores/          Clases, linealidad e intermodulación
    redes_y_filtros/         Adaptación, filtros, resonadores SAW y polarización
    deteccion_y_control/     Amplificadores logarítmicos y control de nivel
    pcb_termica_emi/         Layout, gestión térmica y blindaje
```

## Hojas de datos

| Componente | Clave | Archivo |
|---|---|---|
| AD8307, amplificador logarítmico | `adi_ad8307` | `hojas_de_datos/analog_devices/AD8307.pdf` |
| GALI-1+, amplificador MMIC | `minicircuits_gali1` | `hojas_de_datos/mini-circuits/GALI-1+.pdf` |
| ZCBP6-416R5-S+, filtro cerámico | `minicircuits_zcbp6` | `hojas_de_datos/mini-circuits/ZCBP6-416R5-S+.pdf` |
| SF2446E, filtro SAW | `murata_sf2446e` | `hojas_de_datos/murata/SF2446E.pdf` |
| HDR435.7M, resonador SAW | `shoulder_hdr4357` | `hojas_de_datos/shoulder/HDR435.7M_S3.pdf` |
| Serie HDR SMD-6 | `shoulder_hdr_smd6` | `hojas_de_datos/shoulder/HDR_serie_SMD-6.pdf` |
| TA2209A, filtro SAW | `golledge_ta2209a` | `hojas_de_datos/golledge/TA2209A_MP09266.pdf` |
| RD02MUS1, MOSFET de RF | `mitsubishi_rd02mus1` | `hojas_de_datos/mitsubishi/RD02MUS1.pdf` |
| FR406, laminado | `isola_fr406` | `hojas_de_datos/isola/FR406.pdf` |
| Laminados Rogers, desgasificación | `rogers_outgassing` | `hojas_de_datos/rogers/RO4000_desgasificacion.pdf` |
| CubeSat Kit (Pumpkin) | `pumpkin_protoboard`, `pumpkin_mb`, `pumpkin_db` | `hojas_de_datos/pumpkin/` |
| Dispensador CSD | `psc_csd_datasheet` | `hojas_de_datos/planetary_systems/CSD_2002337G.pdf` |

Sin PDF directo (página del fabricante o del distribuidor):

- PE4312, atenuador digital (`psemi_pe4312`): https://www.psemi.com/products/digital-step-attenuators-dsa/pe4312
- SF2446E en DigiKey (`akoustis_sf2446e`): https://www.digikey.at/en/products/detail/akoustis-rfmi/SF2446E/25677067
- RO3101C-11, resonador SAW (`rfmi_ro3101c`): https://www.digikey.com/en/products/detail/rfmi/RO3101C-11/12178721
- AFT05MS004N (`nxp_aft05ms004n`): https://nxp.com/products/rf/rf-power/rf-mobile-radio/136-941-mhz-4-w-7-5-v-wideband-rf-power-ldmos-transistor:AFT05MS004N
- AFT05MS003N (`nxp_aft05ms003n`): https://nxp.com/products/no-longer-manufactured/3-w-cw-over-1-8-941-mhz-7-5-v-wideband-rf-power-ldmos-transistor:AFT05MS003N
- RD02MUS1B en RF Parts (`rfparts_rd02mus1b`): https://www.rfparts.com/rd02mus1b-t112.html
- Laminados RO4000 (`rogers_ro4000`, `rogers_ro4000_ds`, `rogers_ro4350b`, `rogers_ro4360g2`): https://www.rogerscorp.com/advanced-electronics-solutions/ro4000-series-laminates

## Documentos sin acceso libre

Libros, artículos y normas que se consultan en biblioteca o se compran:

- Libros: `pozar2011`, `gonzalez1996`, `maral2020`, `cripps2006`, `matthaei1964`, `johnson1993`, `simons2001`, `ott2009`
- Artículos: `ghione1983`, `sain2015`, `douville1978`, `dawson2023`, `yagci2013`, `duman2013`, `vacca2006`
- Normas: `ecss_q_st_70_60c`, `ecss_q_st_70_02c`, `ecss_e_st_20_07c`, `ipc_6012fs`, `ipc_tm650_2557`, `itu_sm1541`

## Páginas web citadas

Se consultan en línea; el enlace está en la entrada de cada clave en `bibliografia.bib`.

- CubeSat y PC/104: `calpoly_cds_announcement`, `calpoly_cubesatinfo`, `nasa_outgassing_db`, `rocketlab_dispensers`, `wiki_pc104`, `cubesatshop_faq`, `amsat_pacsatdev_pc104`, `littlebird_ardusat`
- Transpondedores y misiones: `ncvec_e2a`, `amsat_ao73`, `amsat_ao109`, `krebs_lilacsat2`, `amsatuk_jy1sat`, `arrl_huskysat1`, `wiki_funcube1`, `krebs_funcube1`, `krebs_jy1sat`, `amsatuk_xw2`, `satnogs_xw2e`, `kung_xw2`, `wiki_fox1e`, `arrl_fox1e`, `brno_psat`, `iaru_requirements2010`, `arrl_r2_bandplan2013`, `belter_amsatbb_doppler`, `patente_7184724`
- Amplificadores y transistores: `rfe_amp_classes`, `doubior_classes`, `baker_gan`, `rfe_breakdown`, `rfe_hbt`
- Redes, filtros y polarización: `rfe_lmatch`, `rfe_smith_matching`, `usimmics_smith`, `rfe_series_shunt`, `rs_loadpull`, `steer_filters`, `ve1alq_atenuadores`, `rfcafe_vswr_reduction`, `minicircuits_an70001`, `rfe_bias_mmic`, `rfe_stability`, `rfe_aux_stability`, `rfe_oscillation`
- Detección y control: `adi_aae28`, `adi_logamp_pulse`, `adi_an1507`, `nash_rfpower1`
- PCB, térmica y blindaje: `steer_microstrip`, `steer_microstrip_design`, `rfe_gcpw`, `flexcompute_gcpw`, `johnson_via`, `spacematdb_n205`, `rfe_shielded_compartment`, `jlcpcb_capabilities`
