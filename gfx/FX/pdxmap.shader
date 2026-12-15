Includes = {
    "constants.fxh"
    "standardfuncsgfx.fxh"
    "tiled_pointlights.fxh"
    "pdxmap.fxh"
    "shadow.fxh"
    "fow.fxh"
}

PixelShader =
{
    Samplers =
    {
        TerrainDiffuse =
        {
            Index = 0
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        HeightNormal =
        {
            Index = 1
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        TerrainColorTint =
        {
            Index = 2
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        SnowTexture =
        {
            Index = 3
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        TerrainNormal =
        {
            Index = 4
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        TerrainIDMap =
        {
            Index = 5
            MagFilter = "Point"
            MinFilter = "Point"
            MipFilter = "None"
            AddressU = "Clamp"
            AddressV = "Clamp"
        }
        ProvinceSecondaryColorMap =
        {
            Index = 6
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        SnowMudData =
        {
            Index = 7
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        CityLightsAndSnowNoise =
        {
            Index = 8
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        MudNormalSpec =
        {
            Index = 9
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        LightIndexMap =
        {
            Index = 10
            MagFilter = "Point"
            MinFilter = "Point"
            MipFilter = "Point"
            AddressU = "Clamp"
            AddressV = "Clamp"
        }
        LightDataMap =
        {
            Index = 11
            MagFilter = "Point"
            MinFilter = "Point"
            MipFilter = "Point"
            AddressU = "Clamp"
            AddressV = "Clamp"
        }
        ShadowMap =
        {
            Index = 12
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
            Type = "Shadow"
        }
        MudDiffuseGloss =
        {
            Index = 13
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Wrap"
            AddressV = "Wrap"
        }
        GradientBorderChannel1 =
        {
            Index = 14
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Clamp"
            AddressV = "Clamp"
        }
        GradientBorderChannel2 =
        {
            Index = 15
            MagFilter = "Linear"
            MinFilter = "Linear"
            MipFilter = "Linear"
            AddressU = "Clamp"
            AddressV = "Clamp"
        }
    }
}


VertexStruct VS_INPUT_TERRAIN_NOTEXTURE
{
    int4 position           : POSITION;
    int2 height             : TEXCOORD0;
};

VertexStruct VS_OUTPUT_TERRAIN
{
    float4 position         : PDX_POSITION;
    float2 uv               : TEXCOORD0;
    float2 uv2              : TEXCOORD1;
    float3 prepos           : TEXCOORD2;
    float4 vShadowProj      : TEXCOORD3;
    float4 vScreenCoord     : TEXCOORD4;
};


VertexShader =
{
    MainCode VertexShader
    [[
        VS_OUTPUT_TERRAIN main( const VS_INPUT_TERRAIN_NOTEXTURE VertexIn )
        {
            VS_OUTPUT_TERRAIN VertexOut;
            
            float2 pos = VertexIn.position.xy * QuadOffset_Scale_IsDetail.z + QuadOffset_Scale_IsDetail.xy;
        
            float vSatPosZ = saturate( VertexIn.position.z );
            float vUseAltHeight = vSatPosZ * vSnap[ clamp( int( VertexIn.position.z - 1.0f ), 0, 3 ) ];
        
            pos += vUseAltHeight 
                * float2( 1.0f - VertexIn.position.w, VertexIn.position.w )
                * QuadOffset_Scale_IsDetail.z;
        
            VertexOut.uv = float2( ( pos.x + 0.5f ) / MAP_SIZE_X,  ( pos.y + 0.5f ) / MAP_SIZE_Y );
            VertexOut.uv2.x = ( pos.x + 0.5f ) / MAP_SIZE_X;
            VertexOut.uv2.y = ( pos.y + 0.5f - MAP_SIZE_Y ) / -MAP_SIZE_Y;  
            VertexOut.uv2.xy *= float2( MAP_POW2_X, MAP_POW2_Y );
        
            float vHeight = VertexIn.height.x * ( 1.0f - vUseAltHeight ) + VertexIn.height.y * vUseAltHeight;
            vHeight *= 0.01f;
        
            VertexOut.prepos = float3( pos.x, vHeight, pos.y );
            VertexOut.position = mul( ViewProjectionMatrix, float4( VertexOut.prepos, 1.0f ) );
            
            VertexOut.vShadowProj = mul( ShadowMapTextureMatrix, float4( VertexOut.prepos, 1.0f ) );
            
            VertexOut.vScreenCoord.x = ( VertexOut.position.x * 0.5 + VertexOut.position.w * 0.5 );
            VertexOut.vScreenCoord.y = ( VertexOut.position.w * 0.5 - VertexOut.position.y * 0.5 );
        #ifdef PDX_OPENGL
            VertexOut.vScreenCoord.y = -VertexOut.vScreenCoord.y;
        #endif  
            VertexOut.vScreenCoord.z = VertexOut.position.w;
            VertexOut.vScreenCoord.w = VertexOut.position.w;    
        
            return VertexOut;
        }
    ]]
}

PixelShader =
{   
    MainCode PixelShaderTerrain
    [[      
        float MarshIceHash( float2 p )
        {
            p = frac( p * float2( 123.34f, 456.21f ) );
            p += dot( p, p + 45.32f );
            return frac( p.x * p.y );
        }

        float2 MarshIceHash2( float2 p )
        {
            float3 p3 = frac( float3( p.xyx ) * float3( 0.1031f, 0.1030f, 0.0973f ) );
            p3 += dot( p3, p3.yzx + 33.33f );
            return frac( ( p3.xx + p3.yz ) * p3.zy );
        }

        float MarshIceNoise2D( float2 p )
        {
            float2 i = floor( p );
            float2 f = frac( p );
            float2 u = f * f * ( 3.0f - 2.0f * f );
            float a = MarshIceHash( i );
            float b = MarshIceHash( i + float2( 1.0f, 0.0f ) );
            float c = MarshIceHash( i + float2( 0.0f, 1.0f ) );
            float d = MarshIceHash( i + float2( 1.0f, 1.0f ) );
            return lerp( lerp( a, b, u.x ), lerp( c, d, u.x ), u.y );
        }

        float MarshIceFBM( float2 p )
        {
            float v = 0.0f;
            float a = 0.5f;
            v += a * MarshIceNoise2D( p ); p *= 2.03f; a *= 0.5f;
            v += a * MarshIceNoise2D( p ); p *= 2.01f; a *= 0.5f;
            v += a * MarshIceNoise2D( p );
            return v;
        }

        float VoronoiCrackEdgeDist( float2 p, float2 vWarpOffset )
        {
            float2 warp = float2(
                MarshIceFBM( p * 0.85f + float2( 3.1f, 7.4f ) + vWarpOffset ),
                MarshIceFBM( p * 0.85f + float2( 11.7f, 2.9f ) - vWarpOffset * 0.85f )
            ) - 0.5f;
            p += warp * 0.90f;

            float2 n = floor( p );
            float2 f = frac( p );
            float md1 = 8.0f;
            float md2 = 8.0f;
            for ( int j = -1; j <= 1; j++ )
            {
                for ( int i = -1; i <= 1; i++ )
                {
                    float2 g = float2( float( i ), float( j ) );
                    float2 o = MarshIceHash2( n + g );
                    float2 r = g + o - f;
                    float d = dot( r, r );
                    if ( d < md1 )
                    {
                        md2 = md1;
                        md1 = d;
                    }
                    else if ( d < md2 )
                    {
                        md2 = d;
                    }
                }
            }
            return sqrt( md2 ) - sqrt( md1 );
        }

        float MarshIceCracks( float2 p )
        {
            return 1.0f - smoothstep( 0.015f, 0.135f, VoronoiCrackEdgeDist( p, float2( 0.0f, 0.0f ) ) );
        }

        float IsMarshTile( float u, float v )
        {
            // Terrain texture 6 (marsh) maps to atlas tile (IndexU = 2, IndexV = 1)
            return step( abs( u - 2.0f ) + abs( v - 1.0f ), 0.1f );
        }

        float IsUrbanTile( float u, float v )
        {
            // Terrain texture 10 (urban_terrain) maps to atlas tile (IndexU = 2, IndexV = 2)
            return step( abs( u - 2.0f ) + abs( v - 2.0f ), 0.1f );
        }

        float4 main( VS_OUTPUT_TERRAIN Input ) : PDX_COLOR
        {
            float2 vOffsets = float2( -0.5f / MAP_SIZE_X, -0.5f / MAP_SIZE_Y );
            
            float vAllSame;
            float4 IndexU;
            float4 IndexV;
            calculate_map_tex_index( tex2D( TerrainIDMap, Input.uv + vOffsets.xy ), IndexU, IndexV, vAllSame );
                        
            float2 vTileRepeat = Input.uv2 * TERRAIN_TILE_FREQ;
            vTileRepeat.x *= MAP_SIZE_X/MAP_SIZE_Y;
            
            float lod = clamp( mipmapLevel( vTileRepeat ) - 0.85f, 0.0f, 6.0f );
            float vMipTexels = exp2( ATLAS_TEXEL_POW2_EXPONENT - lod );
            float vUrbanLod = clamp( lod + 0.80f, 0.0f, 6.0f );
            float vUrbanMipTexels = exp2( ATLAS_TEXEL_POW2_EXPONENT - vUrbanLod );

            float vUrbanW = IsUrbanTile( IndexU.w, IndexV.w );
            float4 vSampleW = sample_terrain( IndexU.w, IndexV.w, vTileRepeat, lerp( vMipTexels, vUrbanMipTexels, vUrbanW ), lerp( lod, vUrbanLod, vUrbanW ) );
            float4 diffuse = tex2Dlod( TerrainDiffuse, vSampleW ).rgba;
            float vGlossiness = diffuse.a;

            float4 terrain_normalRaw = tex2Dlod( TerrainNormal, vSampleW );
            float vMarshWeight = IsMarshTile( IndexU.w, IndexV.w );

            if ( vAllSame < 1.0f )
            {
                float vUrbanRD = IsUrbanTile( IndexU.x, IndexV.x );
                float vUrbanLU = IsUrbanTile( IndexU.y, IndexV.y );
                float vUrbanRU = IsUrbanTile( IndexU.z, IndexV.z );
                float4 vSampleRD = sample_terrain( IndexU.x, IndexV.x, vTileRepeat, lerp( vMipTexels, vUrbanMipTexels, vUrbanRD ), lerp( lod, vUrbanLod, vUrbanRD ) );
                float4 vSampleLU = sample_terrain( IndexU.y, IndexV.y, vTileRepeat, lerp( vMipTexels, vUrbanMipTexels, vUrbanLU ), lerp( lod, vUrbanLod, vUrbanLU ) );
                float4 vSampleRU = sample_terrain( IndexU.z, IndexV.z, vTileRepeat, lerp( vMipTexels, vUrbanMipTexels, vUrbanRU ), lerp( lod, vUrbanLod, vUrbanRU ) );

                float4 ColorRD = tex2Dlod( TerrainDiffuse, vSampleRD ).rgba;
                float4 ColorLU = tex2Dlod( TerrainDiffuse, vSampleLU ).rgba;
                float4 ColorRU = tex2Dlod( TerrainDiffuse, vSampleRU ).rgba;

                float4 terrain_normalRD = tex2Dlod( TerrainNormal, vSampleRD );
                float4 terrain_normalLU = tex2Dlod( TerrainNormal, vSampleLU );
                float4 terrain_normalRU = tex2Dlod( TerrainNormal, vSampleRU );

                float2 vFrac = frac( float2( Input.uv.x * MAP_SIZE_X - 0.5f, Input.uv.y * MAP_SIZE_Y - 0.5f ) );
                float2 vSmoothFrac = vFrac * vFrac * ( 3.0f - 2.0f * vFrac );

                diffuse = lerp( 
                    lerp( ColorRU, ColorLU, vSmoothFrac.x ),
                    lerp( ColorRD, diffuse, vSmoothFrac.x ), 
                        vSmoothFrac.y );

                terrain_normalRaw = lerp( 
                    lerp( terrain_normalRU, terrain_normalLU, vSmoothFrac.x ),
                    lerp( terrain_normalRD, terrain_normalRaw, vSmoothFrac.x ), 
                        vSmoothFrac.y );

                float vMarshRD = IsMarshTile( IndexU.x, IndexV.x );
                float vMarshLU = IsMarshTile( IndexU.y, IndexV.y );
                float vMarshRU = IsMarshTile( IndexU.z, IndexV.z );
                vMarshWeight = lerp(
                    lerp( vMarshRU, vMarshLU, vSmoothFrac.x ),
                    lerp( vMarshRD, vMarshWeight, vSmoothFrac.x ),
                        vSmoothFrac.y );
            }

            // Detect blue-dominant water pools inside marsh tile 6 before GetOverlay darkens diffuse
            float vMarshLakeMask = vMarshWeight * smoothstep( 0.006f, 0.038f, diffuse.b - max( diffuse.r, diffuse.g ) );

            float3 terrain_normal = terrain_normalRaw.rbg - 0.5f;
            terrain_normal.xy *= 1.15f;
            float vSpec = 0.0f;

            // RotateVectorByVector((0, 1, 0), terrain_normal) == terrain_normal
            float3 normal = SafeNormalize3( terrain_normal, float3( 0.0f, 1.0f, 0.0f ) );

            float4 TerrainColor = tex2D( TerrainColorTint, Input.uv2 );
            float vWaterMask = smoothstep( 9.48f, 9.22f, Input.prepos.y );

            float3 vGlobeNormal = CalcGlobeNormal( Input.prepos.xz );
            float vNightFactor = DayNightFactor( vGlobeNormal );

            float vSnowAlpha = 1.0f;
            float vLandSnowCover = 0.0f;
            diffuse.rgb = GetOverlay( diffuse.rgb, float3( 0.0f, 0.0f, 0.0f ), COLORMAP_OVERLAY_STRENGTH );

            float4 vMudSnow = GetMudSnowColor( Input.prepos, SnowMudData );
        #ifndef PDX_OPENGL
            [branch]
        #endif
            if ( dot( vMudSnow.bg, vMudSnow.bg ) > 0.0001f )
            {
                diffuse.rgb = ApplySnowWithCover( diffuse.rgb, Input.prepos, normal, vMudSnow, SnowTexture, CityLightsAndSnowNoise,
                    vGlossiness, vSnowAlpha, vLandSnowCover );
            }
        #ifndef PDX_OPENGL
            [branch]
        #endif
            if ( dot( vMudSnow.ra, vMudSnow.ra ) > 0.0001f )
            {
                diffuse.rgb = GetMudColor( diffuse.rgb, vMudSnow, Input.prepos, normal, vGlossiness, vSpec, MudDiffuseGloss,
                    MudNormalSpec );
            }

            // Localized Mount Vesuvius & Mount Etna volcanic rock, radial lava streaks, crater relief & magma fissures
            float3 vVesuviusEmissive = float3( 0.0f, 0.0f, 0.0f );
            float vVesuviusBloom = 0.0f;
            bool bInVesuvius = ( abs( Input.prepos.x - 1940.0f ) < 9.5f && abs( Input.prepos.z - 918.0f ) < 9.5f );
            bool bInEtna = ( abs( Input.prepos.x - 1967.0f ) < 12.5f && abs( Input.prepos.z - 740.0f ) < 12.5f );
        #ifndef PDX_OPENGL
            [branch]
        #endif
            if ( ( bInVesuvius || bInEtna ) && vWaterMask < 0.99f )
            {
                float2 vVolcCenter = bInEtna ? float2( 1967.0f, 740.0f ) : float2( 1940.0f, 918.0f );
                float vVolcScale = bInEtna ? 1.24f : 1.00f;
                float vElevLo = bInEtna ? 13.00f : 10.10f;
                float vElevHi = bInEtna ? 16.00f : 12.60f;

                float2 vVesuvDelta = Input.prepos.xz - vVolcCenter;
                float vRawDist = length( vVesuvDelta );
                float vVesuvDist = vRawDist / vVolcScale;
                float2 vVesuvDir = vVesuvDelta / max( vRawDist, 0.001f );

                float vRockFbm = MarshIceFBM( Input.prepos.xz * 0.75f + float2( 4.2f, 1.9f ) );
                float vFineFbm = MarshIceFBM( Input.prepos.xz * 2.40f + float2( 11.3f, 6.7f ) );
                float vLavaFlowStreak = MarshIceFBM( vVesuvDir * 3.60f + float2( vVesuvDist * 0.42f, vVesuvDist * 0.28f ) + float2( 2.1f, 5.4f ) );

                float vElevMask = smoothstep( vElevLo, vElevHi, Input.prepos.y );
                float vConeMask = ( 1.0f - smoothstep( 1.90f, 5.60f, vVesuvDist + ( vRockFbm - 0.5f ) * 1.25f ) ) * vElevMask * ( 1.0f - vWaterMask );
                float vCraterMask = ( 1.0f - smoothstep( 0.85f, 1.95f, vVesuvDist + ( vFineFbm - 0.5f ) * 0.25f ) ) * ( 1.0f - vWaterMask );
                float vVentCoreMask = ( 1.0f - smoothstep( 0.15f, 0.95f, vVesuvDist + ( vFineFbm - 0.5f ) * 0.18f ) ) * ( 1.0f - vWaterMask );

                float3 vVesuvHeightN = SafeNormalize3( tex2D( HeightNormal, Input.uv2 ).rbg - 0.5f, float3( 0.0f, 1.0f, 0.0f ) );
                normal = SafeNormalize3( lerp( normal, SafeNormalize3( terrain_normal + vVesuvHeightN * 0.50f, vVesuvHeightN ), vConeMask * 0.70f ), normal );

                float3 vReliefDir = SafeNormalize3( float3( 0.55f, 0.62f, 0.56f ), float3( 0.0f, 1.0f, 0.0f ) );
                float vRelief = saturate( dot( vVesuvHeightN, vReliefDir ) );

                float vLum = dot( diffuse.rgb, float3( 0.299f, 0.587f, 0.114f ) );
                float3 vDesatRock = lerp( diffuse.rgb, float3( vLum, vLum, vLum ), 0.65f );

                float3 vAshTint = float3( 0.620f, 0.590f, 0.570f );
                float3 vBasaltTint = float3( 0.360f, 0.340f, 0.340f );
                float3 vScoriaTint = float3( 0.680f, 0.480f, 0.400f );
                float3 vCraterTint = float3( 0.240f, 0.210f, 0.200f );

                float vLavaMask = smoothstep( 0.44f, 0.74f, vLavaFlowStreak ) * smoothstep( 1.60f, 2.50f, vVesuvDist ) * ( 1.0f - smoothstep( 3.90f, 5.60f, vVesuvDist ) );
                float vScoriaMask = smoothstep( 0.52f, 0.82f, vRockFbm ) * smoothstep( 0.35f, 0.75f, vFineFbm );

                float3 vVolcTint = lerp( vAshTint, vBasaltTint, saturate( vLavaMask * 0.85f + ( 1.0f - vRockFbm ) * 0.30f ) );
                vVolcTint = lerp( vVolcTint, vScoriaTint, vScoriaMask * 0.45f );
                vVolcTint = lerp( vVolcTint, vCraterTint, vCraterMask * 0.88f );
                vVolcTint = lerp( vVolcTint, float3( 0.140f, 0.125f, 0.120f ), vVentCoreMask * 0.55f );
                vVolcTint *= ( 0.80f + 0.32f * vRelief );

                diffuse.rgb = lerp( diffuse.rgb, vDesatRock * vVolcTint, vConeMask * 0.85f );
                vSnowAlpha = lerp( vSnowAlpha, 0.0f, saturate( vCraterMask + vConeMask * 0.55f ) );
                vLandSnowCover = lerp( vLandSnowCover, 0.0f, saturate( vCraterMask + vConeMask * 0.55f ) );

                // Coherent volcanic magma pulsation: breathing swell + outward radial heat wave + flexing fissures
                float vMagmaTime = vGlobalTime + ( bInEtna ? 0.0f : 2.1f );
                float vWaveMain = 0.5f + 0.5f * sin( vMagmaTime * 1.75f );
                float vWaveSub = 0.5f + 0.5f * sin( vMagmaTime * 3.10f + 1.1f );
                float vBreath = saturate( vWaveMain * 0.80f + vWaveSub * 0.20f );
                float vRadialWave = 0.5f + 0.5f * sin( vMagmaTime * 1.75f - vVesuvDist * 1.35f - ( vFineFbm - 0.5f ) * 0.55f );
                float vPulseWave = saturate( vBreath * 0.55f + vRadialWave * 0.45f );
                float vPulseSurge = vPulseWave * vPulseWave * ( 3.0f - 2.0f * vPulseWave );

                float2 vMagmaWarp = float2( sin( vMagmaTime * 0.45f ), cos( vMagmaTime * 0.37f ) ) * 0.12f;
                float vEdgeDist = VoronoiCrackEdgeDist( Input.prepos.xz * 2.25f + float2( 0.3f, 0.7f ), vMagmaWarp );

                float vCrackOuter = lerp( 0.090f, 0.170f, vPulseSurge );
                float vCrackCore = 1.0f - smoothstep( 0.012f, vCrackOuter, vEdgeDist );
                float vHaloOuter = lerp( 0.170f, 0.340f, vPulseSurge );
                float vCrackHalo = 1.0f - smoothstep( 0.030f, vHaloOuter, vEdgeDist );

                float vPulseAmp = lerp( 0.32f, 1.08f, vPulseSurge );
                float vCrustGlow = lerp( 0.04f, 0.18f, vPulseSurge );
                float vMagmaCore = vVentCoreMask * ( vCrustGlow + vCrackHalo * 0.24f + vCrackCore * 0.78f ) * vPulseAmp;

                float vRimMask = saturate( vCraterMask - vVentCoreMask * 0.80f );
                float vRimBounce = vRimMask * lerp( 0.02f, 0.22f, vPulseSurge );

                float vHeat = saturate(
                    vVentCoreMask * ( 0.12f + 0.24f * vPulseSurge )
                    + vCrackHalo * ( 0.08f + 0.16f * vPulseSurge )
                    + vCrackCore * ( 0.20f + 0.48f * vPulseSurge )
                );
                float3 vCoolEmber = float3( 0.68f, 0.06f, 0.006f );
                float3 vMoltenOrange = float3( 1.00f, 0.32f, 0.025f );
                float3 vIncandescent = float3( 1.00f, 0.72f, 0.18f );
                float3 vMagmaColor = lerp( vCoolEmber, vMoltenOrange, smoothstep( 0.10f, 0.58f, vHeat ) );
                vMagmaColor = lerp( vMagmaColor, vIncandescent, smoothstep( 0.58f, 0.98f, vHeat ) );
                float3 vRimColor = float3( 0.85f, 0.18f, 0.02f );

                vVesuviusEmissive = vMagmaColor * vMagmaCore + vRimColor * vRimBounce;
                vVesuviusBloom = saturate( vMagmaCore + vRimBounce );
            }

            // Winter marsh lake ice matching river.shader / pdxwater.shader style
        #ifndef PDX_OPENGL
            [branch]
        #endif
            if ( vMarshLakeMask > 0.001f && vWaterMask < 0.99f )
            {
                float vMarshWinter = smoothstep( 0.18f, 0.58f, GetSnow( vMudSnow ) );
                if ( vMarshWinter > 0.001f )
                {
                    float2 vMarshPos = Input.prepos.xz;
                    float vFbmCoarse = MarshIceFBM( vMarshPos * 0.25f );
                    float vFbmFine = MarshIceFBM( vMarshPos * 0.85f + float2( 17.3f, 9.1f ) );
                    float vCracksLarge = MarshIceCracks( vMarshPos * 0.48f );
                    float vCracksSmall = MarshIceCracks( vMarshPos * 1.10f + float2( 7.2f, 4.8f ) );
                    float vCrackMask = saturate( vCracksLarge * 0.70f + vCracksSmall * 0.35f );

                    float vIceThickness = saturate( 0.72f + ( 1.0f - vMarshLakeMask ) * 0.22f + vFbmCoarse * 0.22f - vCracksLarge * 0.20f );
                    float vMarshIceFade = vMarshWinter * vIceThickness * vMarshLakeMask;

                    float3 vIceNormal = SafeNormalize3( float3( ( vFbmFine - 0.5f ) * 0.35f, 1.0f, ( vFbmCoarse - 0.5f ) * 0.35f ), float3( 0.0f, 1.0f, 0.0f ) );
                    normal = SafeNormalize3( lerp( normal, vIceNormal, vMarshIceFade * 0.88f ), normal );

                    float3 vDeepIce = float3( 0.14f, 0.26f, 0.39f );
                    float3 vPlateIce = float3( 0.28f, 0.38f, 0.48f );
                    float3 vFrostSnow = float3( 0.43f, 0.49f, 0.56f );

                    float vFrostFactor = saturate( vFbmCoarse * 0.65f + vFbmFine * 0.45f + ( 1.0f - vMarshLakeMask ) * 0.20f - 0.15f );
                    float3 vMarshIceColor = lerp( vPlateIce, vFrostSnow, vFrostFactor );
                    vMarshIceColor = lerp( vMarshIceColor, vDeepIce * 0.72f, vCrackMask * 0.42f );

                    float vIceOpacity = saturate( vMarshIceFade * ( 0.84f + 0.16f * vFrostFactor - vCrackMask * 0.18f ) );
                    diffuse.rgb = lerp( diffuse.rgb, vMarshIceColor, vIceOpacity );
                }
            }

            // Underwater bathymetry fallback so ocean renders identically when Reflections are disabled
            normal = SafeNormalize3( lerp( normal, float3( 0.0f, 1.0f, 0.0f ), vWaterMask ), float3( 0.0f, 1.0f, 0.0f ) );
            float3 rawWaterTint = TerrainColor.rgb;
            float3 waterColorTint = rawWaterTint * WATER_COLOR_LIGHTNESS;
            float vDeepSea = 1.0f - smoothstep( 0.01f, 0.22f, rawWaterTint.g );
            float vWaterAlpha = saturate( ( Input.prepos.y - 5.3f ) / ( 13.0f - 5.3f ) );

            LightingProperties waterFloorProps;
            waterFloorProps._WorldSpacePos = Input.prepos;
            waterFloorProps._ToCameraDir = vec3(0.0);
            waterFloorProps._Normal = float3( 0.0f, 1.0f, 0.0f );
            waterFloorProps._Diffuse = float3( 0.0392f, 0.3451f, 0.7137f );
            waterFloorProps._Glossiness = 0.0f;
            waterFloorProps._SpecularColor = vec3(0.0);
            waterFloorProps._NonLinearGlossiness = 1.0f;

            float3 waterFloorLight = vec3(0.0);
            CalculateSunLightDiffuseCached( waterFloorProps, 1.0f, vGlobeNormal, vNightFactor, waterFloorLight );
            float3 litWaterFloor = ComposeLightCached( waterFloorProps, waterFloorLight, vec3(0.0), vNightFactor );

            float3 vWaterEyeDir = SafeNormalize3( Input.prepos - vCamPos.xyz, float3( 0.0f, -1.0f, 0.0f ) );
            float vWaterFresnelBias = 0.24f;
            float vWaterFresnel = saturate( -vWaterEyeDir.y ) * 0.5f;
            float vWaterFresnelInv = 1.0f - vWaterFresnel;
            float vWaterFresnelInv2 = vWaterFresnelInv * vWaterFresnelInv;
            float vWaterFresnelInv4 = vWaterFresnelInv2 * vWaterFresnelInv2;
            vWaterFresnel = saturate( vWaterFresnelBias + ( 1.0f - vWaterFresnelBias ) * ( vWaterFresnelInv4 * vWaterFresnelInv4 * vWaterFresnelInv2 ) );

            float3 vWaterDiffuse = saturate( lerp( waterColorTint, litWaterFloor, vWaterAlpha ) * lerp( 1.0f, DEEP_SEA_DARKNESS, vDeepSea ) );
            vWaterDiffuse *= 0.80f * ( 1.0f - vWaterFresnel );

            diffuse.rgb = lerp( diffuse.rgb, vWaterDiffuse, vWaterMask );
            vSnowAlpha = lerp( vSnowAlpha, 0.0f, vWaterMask );

            float vBloomAlpha = 0.0f;
            float vBorderRimMask = 0.0f;
            float vOutlineMult = 1.0f - vWaterMask;
            float2 vOutlineCutoff = lerp( vGBCamDistOverride_GBOutlineCutoff.zw, vGBCamDistOverride_GBOutlineCutoff.zw * GB_OUTLINE_CUTOFF_SEA, vWaterMask );
            gradient_border_apply_rim( diffuse.rgb, normal, Input.uv2, GradientBorderChannel1, GradientBorderChannel2, vOutlineMult, vOutlineCutoff, vGBCamDistOverride_GBOutlineCutoff.xy, vBloomAlpha, vBorderRimMask );

            secondary_color_mask( diffuse.rgb, normal, Input.uv2, ProvinceSecondaryColorMap, vBloomAlpha );

            // Keep winter snow clearly visible over filled country interiors when zoomed out,
            // while keeping country border rims and oceans completely crisp and unaffected.
            float vStrategicSnow = vLandSnowCover * saturate( 1.0f - vBloomAlpha ) * ( 1.0f - vWaterMask ) * ( 1.0f - vBorderRimMask );
            if ( vStrategicSnow > 0.001f )
            {
                float3 vStrategicSnowColor = SNOW_COLOR * 0.88f;
                diffuse.rgb = lerp( diffuse.rgb, vStrategicSnowColor, vStrategicSnow * 0.36f );
            }

            LightingProperties lightingProperties;
            lightingProperties._WorldSpacePos = Input.prepos;
            lightingProperties._ToCameraDir = vec3(0.0);
            lightingProperties._Normal = normal;
            lightingProperties._Diffuse = diffuse.rgb;
            lightingProperties._Glossiness = 0.0f;
            lightingProperties._SpecularColor = vec3(0.0);
            lightingProperties._NonLinearGlossiness = 1.0f;

            float3 diffuseLight = vec3(0.0);
            float4 vShadowFOW = tex2Dproj( ShadowMap, Input.vScreenCoord );
            float vShadowValue = saturate( vShadowFOW.r + ( 1.0f - ShadowFadeFactor ) );
            float fShadowTerm = max( ( 1.0f - SHADOW_WEIGHT_TERRAIN ) + SHADOW_WEIGHT_TERRAIN * vShadowValue, 0.1f );
            fShadowTerm = lerp( fShadowTerm, 1.0f, vWaterMask );

            CalculateSunLightDiffuseCached( lightingProperties, fShadowTerm, vGlobeNormal, vNightFactor, diffuseLight );

            float3 vSunDirWater = CalculateSunDirectionWater( Input.prepos, vGlobeNormal );
            float3 waterDiffuseLight = vec3(0.0);
            float3 waterSpecularLight = vec3(0.0);
            CalculateSunLightDirCached( lightingProperties, 1.0f, vSunDirWater, vNightFactor, waterDiffuseLight, waterSpecularLight );
            diffuseLight = lerp( diffuseLight, waterDiffuseLight, vWaterMask );

            float3 vOut = ComposeLightSnowCached( lightingProperties, diffuseLight, vec3(0.0), vSnowAlpha, vNightFactor );

            vOut = lerp( vOut, diffuse.rgb, BORDER_LIGHT_REMOVAL_FACTOR * ( 1.0f - vBloomAlpha ) * ( 1.0f - vWaterMask ) );

            float3 vFOW = ApplyFOWSampled( vOut, vShadowFOW );
            float vFowRemoval = max( saturate( BORDER_FOW_REMOVAL_FACTOR ) * ( 1.0f - vBloomAlpha ), vWaterMask );
            vOut = lerp( vFOW, vOut, vFowRemoval );

            vOut = DayNightWithBlendCached( vOut, vNightFactor, lerp(BORDER_NIGHT_DESATURATION_MAX, 1.0f, vBloomAlpha) );

            if ( vVesuviusBloom > 0.001f )
            {
                float vMagmaFow = lerp( 1.0f, 0.45f, saturate( vShadowFOW.z ) );
                float vMagmaTimeBoost = lerp( 0.80f, 1.08f, vNightFactor );
                vOut += vVesuviusEmissive * ( vMagmaFow * vMagmaTimeBoost );
            }

            DebugReturn(vOut, lightingProperties, fShadowTerm);

            vOut = saturate( vOut );

            return float4( vOut, max( vNightFactor * CITY_LIGHTS_BLOOM_FACTOR * ( 1.0f - vWaterMask ), vVesuviusBloom * 0.38f ) );
        }       
    ]]

    MainCode PixelShaderUnderwater
    [[
        float4 main( VS_OUTPUT_TERRAIN Input ) : PDX_COLOR
        {
            clip( WATER_HEIGHT - Input.prepos.y + TERRAIN_WATER_CLIP_HEIGHT );

            float3 normal = SafeNormalize3( tex2D( HeightNormal, Input.uv2 ).rbg - 0.5f, float3( 0.0f, 1.0f, 0.0f ) );
            float3 diffuse = tex2D( TerrainDiffuse, Input.uv2 * float2(( MAP_SIZE_X / 32.0f ), ( MAP_SIZE_Y / 32.0f ) ) ).rgb;

            float3 rawWaterTint = tex2D( TerrainColorTint, Input.uv2 ).rgb;
            float3 waterColorTint = rawWaterTint * WATER_COLOR_LIGHTNESS;
            float vDeepSea = 1.0f - smoothstep( 0.01f, 0.22f, rawWaterTint.g );

            float vMin = 5.3f;
            float vMax = 13.0f; 

            float vWaterAlpha = saturate(( Input.prepos.y - vMin ) / ( vMax - vMin ) );

            LightingProperties lightingProperties;
            lightingProperties._WorldSpacePos = Input.prepos;
            lightingProperties._ToCameraDir = vec3(0.0);
            lightingProperties._Normal = normal;
            lightingProperties._Diffuse = diffuse;

            lightingProperties._Glossiness = 0.0f;
            lightingProperties._SpecularColor = vec3(0.0);
            lightingProperties._NonLinearGlossiness = 1.0f;

            float3 diffuseLight = vec3(0.0);
            float fShadowTerm = 1.0f;

            float3 vGlobeNormal = CalcGlobeNormal( Input.prepos.xz );
            float vNightFactor = DayNightFactor( vGlobeNormal );

            CalculateSunLightDiffuseCached( lightingProperties, fShadowTerm, vGlobeNormal, vNightFactor, diffuseLight );

            float3 vOut = ComposeLightCached( lightingProperties, diffuseLight, vec3(0.0), vNightFactor );

            vOut = lerp( waterColorTint, vOut, vWaterAlpha );
            vOut *= lerp( 1.0f, DEEP_SEA_DARKNESS, vDeepSea );

            return float4( vOut, 1.0f );
        }
    ]]

    MainCode PixelShaderTerrainUnlit
    [[
        float4 main( VS_OUTPUT_TERRAIN Input ) : PDX_COLOR
        {   
            float fShadowTerm = CalculateShadow( Input.vShadowProj, ShadowMap);
            
            float FogColorFactor = 0.0;
            float FogAlphaFactor = 0.0;
            GetFogFactors( FogColorFactor, FogAlphaFactor, Input.prepos, 0.0, TerrainDiffuse, HeightNormal, TerrainColorTint);
            return float4( fShadowTerm, FogColorFactor, FogAlphaFactor, 1.0f );
        }
    ]]
}


BlendState BlendState
{
    BlendEnable = no
    AlphaTest = no
    WriteMask = "RED|GREEN|BLUE|ALPHA"
}


Effect terrain_low_gfx
{
    VertexShader = "VertexShader"
    PixelShader = "PixelShaderTerrain"
}

Effect terrain
{
    VertexShader = "VertexShader"
    PixelShader = "PixelShaderTerrain"
}

Effect underwater
{
    VertexShader = "VertexShader"
    PixelShader = "PixelShaderUnderwater"
}

Effect terrainunlit
{
    VertexShader = "VertexShader"
    PixelShader = "PixelShaderTerrainUnlit" 
}